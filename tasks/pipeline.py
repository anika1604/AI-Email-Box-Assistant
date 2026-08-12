"""
AI Pipeline – Workstream 3
Task/Deadline Extraction & Draft Reply Generation

Two public functions:
    extract_tasks(thread)  -> list[dict]   (structured JSON mode)
    draft_reply(thread)    -> str           (free-text generation)

Uses OpenAI GPT-4o-mini via the official SDK.
"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from pii_sanitizer import sanitize_thread, rehydrate_text

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Load .env from the ai-pipeline directory (supports running from any cwd)
_ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(_ENV_PATH)

_client: OpenAI | None = None
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def _get_client() -> OpenAI:
    """Lazy-initialise the OpenAI client so import never fails."""
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "OPENAI_API_KEY is not set. "
                "Copy .env.example → .env and add your key."
            )
        _client = OpenAI(api_key=api_key)
    return _client


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _flatten_thread(thread: dict) -> str:
    """Concatenate all messages in a thread into a readable conversation."""
    parts: list[str] = []
    parts.append(f"Subject: {thread['subject']}")
    parts.append(f"Participants: {', '.join(thread['participants'])}")
    parts.append("")
    for msg in thread["messages"]:
        parts.append(f"From: {msg['from']}")
        parts.append(f"Date: {msg['date']}")
        parts.append(msg["body"])
        parts.append("---")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# extract_tasks
# ---------------------------------------------------------------------------

_EXTRACT_TASKS_SYSTEM = """\
You are an expert executive assistant that reads email threads and extracts \
actionable tasks with their deadlines.

Rules:
- Only extract concrete, actionable tasks (things someone needs to DO).
- Do NOT include vague mentions, FYI items, or social pleasantries.
- For each task, provide:
    "description": a clear, concise description of the task.
    "deadline": the deadline as a DATE-ONLY string in YYYY-MM-DD format \
(e.g. "2026-08-15"), or null if no specific deadline is mentioned. \
Do NOT include time or timezone — date only.
- If there are no actionable tasks in the thread, return an empty list.
- Return ONLY valid JSON in this exact schema:
  {"tasks": [{"description": "...", "deadline": "YYYY-MM-DD or null"}]}
"""


def extract_tasks(thread: dict) -> list[dict]:
    """
    Extract actionable tasks and deadlines from an email thread.

    Args:
        thread: A dict following the shared email thread schema.

    Returns:
        A list of dicts, each with "description" (str) and "deadline"
        (ISO date str or None).
    """
    clean_thread, _ = sanitize_thread(thread)
    conversation = _flatten_thread(clean_thread)
    client = _get_client()

    try:
        response = client.chat.completions.create(
            model=MODEL,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": _EXTRACT_TASKS_SYSTEM},
                {
                    "role": "user",
                    "content": (
                        f"Extract all actionable tasks from this email thread:\n\n"
                        f"{conversation}"
                    ),
                },
            ],
            temperature=0.1,  # low temp for deterministic extraction
        )
        raw = response.choices[0].message.content
        parsed = json.loads(raw)
        tasks = parsed.get("tasks", [])

        # Normalise: ensure every task has the expected keys
        normalised: list[dict] = []
        for t in tasks:
            deadline_raw = t.get("deadline")
            # Normalise: strip any time component (e.g. "2026-08-16T17:00:00Z" -> "2026-08-16")
            if isinstance(deadline_raw, str) and "T" in deadline_raw:
                deadline_raw = deadline_raw.split("T")[0]
            normalised.append(
                {
                    "description": str(t.get("description", "")),
                    "deadline": deadline_raw if deadline_raw else None,
                }
            )
        return normalised

    except Exception as exc:
        print(f"[extract_tasks] Error: {exc}")
        return []


# ---------------------------------------------------------------------------
# draft_reply
# ---------------------------------------------------------------------------

_DRAFT_REPLY_SYSTEM = """\
You are a professional email assistant. Given an email thread, draft a \
reply from the perspective of the most recent recipient.

Guidelines:
- Professional but warm tone.
- Keep it concise (3-6 sentences).
- Acknowledge the key points raised in the thread.
- Confirm any action items assigned to the recipient.
- Offer clear next steps where appropriate.
- Do NOT include a subject line – just the body of the reply.
- Use a standard email sign-off (e.g., "Best regards," followed by a \
placeholder name).
"""


def draft_reply(thread: dict) -> str:
    """
    Generate a professional draft reply to an email thread.

    Args:
        thread: A dict following the shared email thread schema.

    Returns:
        A string containing the suggested reply body.
    """
    clean_thread, mapping = sanitize_thread(thread)
    conversation = _flatten_thread(clean_thread)

    # Identify the most recent recipient for context
    last_msg = clean_thread["messages"][-1]
    sender = last_msg["from"]
    recipients = [p for p in clean_thread["participants"] if p != sender]
    reply_as = recipients[0] if recipients else clean_thread["participants"][0]

    client = _get_client()

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": _DRAFT_REPLY_SYSTEM},
                {
                    "role": "user",
                    "content": (
                        f"Draft a reply to this thread as {reply_as}.\n\n"
                        f"{conversation}"
                    ),
                },
            ],
            temperature=0.7,  # slightly creative for natural replies
        )
        raw_reply = response.choices[0].message.content.strip()
        return rehydrate_text(raw_reply, mapping)

    except Exception as exc:
        print(f"[draft_reply] Error: {exc}")
        return (
            "Thank you for your email. I'll review the details and "
            "get back to you shortly.\n\nBest regards"
        )
