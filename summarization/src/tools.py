"""
Deterministic "tools" the importance agent can call via OpenAI function
calling. These are plain Python — no LLM inside them — which is the point:
the model reasons over structured facts instead of guessing everything
from raw text.
"""
import os
import re
from datetime import datetime, timedelta

# Configure this to your org's domain(s), comma separated, e.g. "acmecorp.com"
COMPANY_DOMAINS = [
    d.strip().lower()
    for d in os.getenv("COMPANY_DOMAINS", "acmecorp.com").split(",")
    if d.strip()
]

_WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

_RELATIVE_PATTERNS = [
    (r"\btoday\b", 0),
    (r"\btomorrow\b", 1),
    (r"\beod\b", 0),
    (r"\bend of day\b", 0),
    # "this/next week" alone is too vague/common to count as a real deadline
    # (newsletters say it all the time) — only count it when paired with an
    # actionable qualifier like "by"/"before"/"due".
    (r"\b(by|before|due)\s+this week\b", 4),
    (r"\b(by|before|due)\s+next week\b", 9),
]


def parse_deadline(text: str, reference_date: str = None) -> dict:
    """
    Scan free text for deadline language and estimate days-until-deadline.
    This is intentionally simple/regex-based (fast, free, deterministic) —
    the LLM is not needed for this part, which is exactly why it's a tool
    rather than another prompt.

    Returns: {"deadline_found": bool, "raw_phrase": str|None, "estimated_days_until": int|None}
    """
    if not text:
        return {"deadline_found": False, "raw_phrase": None, "estimated_days_until": None}

    lowered = text.lower()

    # Weekday mentions: "by Friday", "before Monday"
    weekday_match = re.search(
        r"\b(by|before|until|due)\s+(" + "|".join(_WEEKDAYS) + r")\b", lowered
    )
    if weekday_match:
        target_day = weekday_match.group(2)
        ref = datetime.fromisoformat(reference_date) if reference_date else datetime.utcnow()
        target_idx = _WEEKDAYS.index(target_day)
        days_ahead = (target_idx - ref.weekday()) % 7
        days_ahead = days_ahead if days_ahead != 0 else 7  # "by Friday" said on Friday = next Friday
        return {
            "deadline_found": True,
            "raw_phrase": weekday_match.group(0),
            "estimated_days_until": days_ahead,
        }

    # Relative phrases: "today", "tomorrow", "EOD", "this week"
    for pattern, days in _RELATIVE_PATTERNS:
        if re.search(pattern, lowered):
            return {
                "deadline_found": True,
                "raw_phrase": re.search(pattern, lowered).group(0),
                "estimated_days_until": days,
            }

    # Explicit date-ish mentions e.g. "August 13", "8/13"
    date_match = re.search(
        r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{1,2}\b",
        lowered,
    )
    if date_match:
        return {
            "deadline_found": True,
            "raw_phrase": date_match.group(0),
            "estimated_days_until": None,  # can't reliably compute without full date parsing
        }

    return {"deadline_found": False, "raw_phrase": None, "estimated_days_until": None}


def check_sender_domain(sender_email: str) -> dict:
    """
    Classify sender as internal (same org) vs external.
    Returns: {"domain": str, "is_internal": bool}
    """
    if not sender_email or "@" not in sender_email:
        return {"domain": None, "is_internal": False}

    domain = sender_email.split("@")[-1].lower().strip()
    return {"domain": domain, "is_internal": domain in COMPANY_DOMAINS}


_REPLY_CUES = [
    r"\?\s*$",
    # "please" followed by a request verb, allowing filler words in between
    # (e.g. "please also share", "please kindly confirm")
    r"\bplease\b(\s+\w+){0,2}\s+(confirm|let me know|advise|review|approve|send|share|reply|respond)\b",
    r"\bcan you\b",
    r"\bcould you\b",
    r"\blet me know\b",
    r"\bwaiting on\b",
    r"\bneed your\b",
    r"\brequire your\b",
]


def is_reply_expected(last_message_body: str) -> dict:
    """
    Heuristic check on whether the most recent message is asking the user
    for a response/action, vs. purely informational (e.g. a newsletter or FYI).
    Returns: {"reply_expected": bool, "matched_cue": str|None}
    """
    if not last_message_body:
        return {"reply_expected": False, "matched_cue": None}

    lowered = last_message_body.lower().strip()
    for pattern in _REPLY_CUES:
        match = re.search(pattern, lowered)
        if match:
            return {"reply_expected": True, "matched_cue": match.group(0).strip()}

    return {"reply_expected": False, "matched_cue": None}