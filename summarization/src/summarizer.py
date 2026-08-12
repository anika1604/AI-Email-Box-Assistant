"""
P2 — Summarization / Importance module.

Two pure functions:
    summarize_thread(thread: dict) -> str
    score_importance(thread: dict) -> dict

Does NOT touch /frontend or /backend. Reads nothing but the thread dict
passed in — callers (main.py, or later the backend service) are
responsible for I/O.
"""
import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

_client = None


def _get_client() -> OpenAI:
    """Lazy singleton so importing this module doesn't require an API key
    (useful for tests that only check parsing logic)."""
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Copy .env.example to .env and add your key."
            )
        _client = OpenAI(api_key=api_key)
    return _client


MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def _thread_to_text(thread: dict) -> str:
    """Flatten a thread object into plain text for prompting."""
    lines = [f"Subject: {thread.get('subject', 'N/A')}"]
    for msg in thread.get("messages", []):
        sender = msg.get("sender", "Unknown")
        timestamp = msg.get("timestamp", "")
        body = msg.get("body") or msg.get("snippet") or ""
        lines.append(f"\nFrom: {sender} ({timestamp})")
        lines.append(body)
    return "\n".join(lines)


def summarize_thread(thread: dict) -> str:
    """Return a 2-3 sentence summary of the email thread."""
    thread_text = _thread_to_text(thread)

    response = _get_client().chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You summarize email threads for a busy professional. "
                    "Write exactly 2-3 sentences. Be factual and specific: "
                    "mention who wants what and any dates. No preamble, "
                    "no 'This email is about...' filler."
                ),
            },
            {"role": "user", "content": thread_text},
        ],
        temperature=0.3,
        max_tokens=150,
    )
    return response.choices[0].message.content.strip()


def score_importance(thread: dict) -> dict:
    """Return {"importance": "high"|"medium"|"low", "reason": str}."""
    thread_text = _thread_to_text(thread)

    system_prompt = (
        "You score email thread importance for a busy professional's inbox. "
        "Weigh: urgency language (e.g. 'by Friday', 'ASAP', 'urgent'), "
        "whether the sender is asking the user directly for something, "
        "explicit deadlines, and whether this looks like a newsletter/automated "
        "email (those are almost always low). "
        "Respond ONLY with a JSON object, no other text, in exactly this shape: "
        '{"importance": "high" | "medium" | "low", "reason": "<one short sentence>"}'
    )

    response = _get_client().chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": thread_text},
        ],
        temperature=0.2,
        max_tokens=100,
        response_format={"type": "json_object"},
    )

    raw = response.choices[0].message.content
    try:
        result = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return {
            "importance": "medium",
            "reason": "Model output could not be parsed; defaulted to medium.",
        }

    if result.get("importance") not in ("high", "medium", "low"):
        result["importance"] = "medium"
    if "reason" not in result:
        result["reason"] = "No reason provided by model."

    return result
