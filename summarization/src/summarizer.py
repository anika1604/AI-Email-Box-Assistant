"""
P2 - Summarization / Importance module.

Two public functions, same contract as before:
    summarize_thread(thread: dict) -> str
    score_importance(thread: dict) -> dict

Internally these are now small agentic pipelines:
    - summarize_thread: generate -> self-critique -> correct if needed
    - score_importance: model calls deterministic tools (deadline parser,
      sender domain check, reply-expected check) -> reasons over the
      structured results -> final JSON verdict

Does NOT touch /frontend or /backend. Reads nothing but the thread dict
passed in - callers (main.py, or later the backend service) own I/O.
"""
import json
import os
import re
from dotenv import load_dotenv
from openai import OpenAI

from src.tools import check_sender_domain, is_reply_expected, parse_deadline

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
        sender = msg.get("from", "Unknown")
        date = msg.get("date", "")
        body = msg.get("body", "")
        lines.append(f"\nFrom: {sender} ({date})")
        lines.append(body)
    return "\n".join(lines)


def _extract_email(from_field: str) -> str:
    """
    The 'from' field may be a bare email ('a@b.com') or a display-name
    form ('Priya Sharma <priya@acmecorp.com>'). Pull out just the email
    so check_sender_domain gets a clean address either way.
    """
    if not from_field:
        return ""
    match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", from_field)
    return match.group(0) if match else from_field.strip()


# ---------------------------------------------------------------------------
# summarize_thread: generate -> self-critique -> correct
# ---------------------------------------------------------------------------

def _generate_initial_summary(thread_text: str) -> str:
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


def _critique_summary(thread_text: str, summary: str) -> dict:
    """
    Second pass: check the summary against the source thread for
    hallucinated facts (wrong dates, wrong names, invented asks/deadlines).
    Returns {"is_accurate": bool, "issues_found": [str], "corrected_summary": str}
    """
    system_prompt = (
        "You are a fact-checker. You will be given an email thread and a "
        "summary of it. Check the summary ONLY against what is actually "
        "stated in the thread - flag any name, date, deadline, or request "
        "in the summary that is not actually supported by the thread text. "
        "Do not flag stylistic choices, only factual errors. "
        "Respond ONLY with JSON in exactly this shape: "
        '{"is_accurate": true|false, "issues_found": ["<short description>", ...], '
        '"corrected_summary": "<2-3 sentence summary, corrected if needed, '
        'otherwise identical to the original>"}'
    )
    user_content = f"THREAD:\n{thread_text}\n\nSUMMARY TO CHECK:\n{summary}"

    response = _get_client().chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        temperature=0.0,
        max_tokens=250,
        response_format={"type": "json_object"},
    )

    raw = response.choices[0].message.content
    try:
        result = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        # If the critique step itself fails, fall back to trusting the
        # original summary rather than breaking the pipeline.
        return {"is_accurate": True, "issues_found": [], "corrected_summary": summary}

    result.setdefault("is_accurate", True)
    result.setdefault("issues_found", [])
    result.setdefault("corrected_summary", summary)
    return result


def summarize_thread(thread: dict, return_debug: bool = False):
    """
    Return a 2-3 sentence summary of the email thread.

    Internally: generate -> self-critique -> auto-correct if the critique
    step finds a factual issue (wrong date/name/ask).

    If return_debug=True, returns a dict with the critique trail instead
    of just the string - useful for demoing the agentic behavior at judging.
    """
    thread_text = _thread_to_text(thread)

    initial_summary = _generate_initial_summary(thread_text)
    critique = _critique_summary(thread_text, initial_summary)

    final_summary = (
        critique["corrected_summary"] if critique["issues_found"] else initial_summary
    )

    if return_debug:
        return {
            "summary": final_summary,
            "initial_summary": initial_summary,
            "was_corrected": bool(critique["issues_found"]),
            "issues_found": critique["issues_found"],
        }

    return final_summary


# ---------------------------------------------------------------------------
# score_importance: tool-using agent
# ---------------------------------------------------------------------------

_TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "parse_deadline",
            "description": (
                "Scan text for deadline language (e.g. 'by Friday', 'EOD', "
                "'tomorrow', a date) and estimate days until that deadline."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Text to scan for deadline mentions."}
                },
                "required": ["text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_sender_domain",
            "description": "Check whether the sender's email domain is internal (same company) or external.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sender_email": {"type": "string", "description": "The sender's email address."}
                },
                "required": ["sender_email"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "is_reply_expected",
            "description": (
                "Check whether the most recent message in the thread is "
                "explicitly asking the user for a reply or action, versus "
                "being purely informational (e.g. a newsletter or FYI)."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "last_message_body": {"type": "string", "description": "Text of the most recent message."}
                },
                "required": ["last_message_body"],
            },
        },
    },
]

_AVAILABLE_TOOLS = {
    "parse_deadline": lambda args: parse_deadline(args.get("text", "")),
    "check_sender_domain": lambda args: check_sender_domain(args.get("sender_email", "")),
    "is_reply_expected": lambda args: is_reply_expected(args.get("last_message_body", "")),
}


def score_importance(thread: dict, return_debug: bool = False):
    """
    Return {"importance": "high"|"medium"|"low", "reason": str}.

    Internally this is a small tool-using agent: the model is given three
    deterministic tools (deadline parser, sender domain checker,
    reply-expected detector), calls whichever it needs, then reasons over
    the structured results to produce a final verdict - instead of
    guessing importance purely from raw text in one shot.

    If return_debug=True, returns a dict including which tools were called
    and their results - useful for demoing the agentic behavior at judging.
    """
    thread_text = _thread_to_text(thread)
    messages = thread.get("messages", [])
    last_message = messages[-1] if messages else {}
    last_sender_email = _extract_email(last_message.get("from", ""))

    system_prompt = (
        "You score email thread importance for a busy professional's inbox. "
        "You have tools available to gather concrete signals - use them "
        "before deciding. Call parse_deadline on the thread text, "
        "check_sender_domain on the most recent sender's email, and "
        "is_reply_expected on the most recent message body. Then weigh: "
        "an approaching deadline + a direct reply request = high. "
        "Informational-only or newsletter-style content = low. "
        "Once you have called the tools, respond with ONLY a JSON object "
        "in exactly this shape: "
        '{"importance": "high" | "medium" | "low", "reason": "<one short sentence citing the signals>"}'
    )

    conversation = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": (
                f"{thread_text}\n\n"
                f"[Most recent sender email: {last_sender_email or 'unknown'}]"
            ),
        },
    ]

    client = _get_client()
    tool_calls_log = []

    # Let the model call tools (bounded loop to avoid runaway calls)
    for _ in range(4):
        response = client.chat.completions.create(
            model=MODEL,
            messages=conversation,
            tools=_TOOL_DEFINITIONS,
            tool_choice="auto",
            temperature=0.1,
        )
        message = response.choices[0].message

        if not message.tool_calls:
            # Model is ready to answer with plain text - break to final parse below
            conversation.append({"role": "assistant", "content": message.content or ""})
            break

        # Append the assistant's tool-call request, then execute each tool
        conversation.append(
            {
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in message.tool_calls
                ],
            }
        )

        for tool_call in message.tool_calls:
            name = tool_call.function.name
            try:
                args = json.loads(tool_call.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}

            handler = _AVAILABLE_TOOLS.get(name)
            result = handler(args) if handler else {"error": f"unknown tool {name}"}
            tool_calls_log.append({"tool": name, "args": args, "result": result})

            conversation.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result),
                }
            )
    else:
        # Loop exhausted without a final text answer - force one below.
        pass

    # Final forced JSON verdict, now that tool results are in the transcript
    final_response = client.chat.completions.create(
        model=MODEL,
        messages=conversation
        + [
            {
                "role": "user",
                "content": (
                    "Based on the tool results above, give your final verdict now. "
                    'Respond ONLY with JSON: {"importance": "high"|"medium"|"low", "reason": "<one sentence>"}'
                ),
            }
        ],
        temperature=0.0,
        max_tokens=100,
        response_format={"type": "json_object"},
    )

    raw = final_response.choices[0].message.content
    try:
        result = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        result = {
            "importance": "medium",
            "reason": "Model output could not be parsed; defaulted to medium.",
        }

    if result.get("importance") not in ("high", "medium", "low"):
        result["importance"] = "medium"
    if "reason" not in result:
        result["reason"] = "No reason provided by model."

    if return_debug:
        result["tool_calls"] = tool_calls_log
        return result

    return {"importance": result["importance"], "reason": result["reason"]}