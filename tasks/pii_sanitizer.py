"""
PII Sanitization & Redaction Engine
Phase 3 - Security, PII, Privacy

Scubs sensitive PII (SSNs, Credit Cards, Secrets/API keys, Phone numbers,
Street addresses) before sending prompts to external LLM APIs (OpenAI).

Functions:
    sanitize_text(text)     -> (scrubbed_text, mapping_dict)
    rehydrate_text(text, mapping) -> restored_text
    sanitize_thread(thread) -> (scrubbed_thread, mapping_dict)
"""

from __future__ import annotations

import re
from typing import Dict, Tuple, Any

# ---------------------------------------------------------------------------
# Regex Patterns for Sensitive Data Detection
# ---------------------------------------------------------------------------

# 1. Social Security Numbers (SSN)
SSN_REGEX = re.compile(
    r"\b(?!000|666|9\d{2})\d{3}[-\s]?(?!00)\d{2}[-\s]?(?!0000)\d{4}\b"
)

# 2. Credit Card Numbers (13-19 digits, hyphens/spaces allowed)
CREDIT_CARD_REGEX = re.compile(
    r"\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13}|6(?:011|5[0-9]{2})[0-9]{12}|(?:\d[ -]*?){13,16})\b"
)

# 3. Phone Numbers (US & International formats)
PHONE_REGEX = re.compile(
    r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"
)

# 4. API Keys & Token Secrets (OpenAI sk-*, AWS AKIA*, GitHub ghp_*, Bearer tokens, etc.)
SECRET_REGEX = re.compile(
    r"\b(?:sk-[a-zA-Z0-9]{20,}|ghp_[a-zA-Z0-9]{36}|AKIA[0-9A-Z]{16}|eyJ[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,})\b",
    re.IGNORECASE,
)

# 5. Street Addresses (e.g., 123 Main St, Suite 400)
ADDRESS_REGEX = re.compile(
    r"\b\d{1,5}\s+[A-Z0-9.\s]{2,20}\s+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Drive|Dr|Lane|Ln|Court|Ct)\b",
    re.IGNORECASE,
)


def luhn_check(card_number: str) -> bool:
    """Validate credit card numbers using Luhn algorithm to avoid false positives."""
    digits = [int(c) for c in card_number if c.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
        return False
    checksum = 0
    reverse_digits = digits[::-1]
    for i, digit in enumerate(reverse_digits):
        if i % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        checksum += digit
    return checksum % 10 == 0


class PIISanitizer:
    """Engine for scanning, redacting, and audit tracking PII in text and email threads."""

    def __init__(self) -> None:
        self.total_redactions: int = 0
        self.redaction_counts: Dict[str, int] = {
            "SSN": 0,
            "CREDIT_CARD": 0,
            "PHONE": 0,
            "SECRET": 0,
            "ADDRESS": 0,
        }

    def sanitize_text(self, text: str) -> Tuple[str, Dict[str, str]]:
        """
        Scrub text of PII and return (scrubbed_text, mapping_dict).
        The mapping_dict maps placeholders like '[REDACTED_SSN_1]' to original values.
        """
        if not text:
            return "", {}

        mapping: Dict[str, str] = {}
        counter: Dict[str, int] = {}
        scrubbed = text

        def get_placeholder(category: str) -> str:
            idx = counter.get(category, 0) + 1
            counter[category] = idx
            return f"[REDACTED_{category}_{idx}]"

        # 1. Redact Secrets / API Keys
        for match in SECRET_REGEX.finditer(scrubbed):
            val = match.group(0)
            placeholder = get_placeholder("SECRET")
            mapping[placeholder] = val
            scrubbed = scrubbed.replace(val, placeholder)
            self.total_redactions += 1
            self.redaction_counts["SECRET"] += 1

        # 2. Redact SSNs
        for match in SSN_REGEX.finditer(scrubbed):
            val = match.group(0)
            placeholder = get_placeholder("SSN")
            mapping[placeholder] = val
            scrubbed = scrubbed.replace(val, placeholder)
            self.total_redactions += 1
            self.redaction_counts["SSN"] += 1

        # 3. Redact Credit Cards (with Luhn check filter)
        for match in CREDIT_CARD_REGEX.finditer(scrubbed):
            val = match.group(0)
            clean_val = "".join(c for c in val if c.isdigit())
            if luhn_check(clean_val):
                placeholder = get_placeholder("CREDIT_CARD")
                mapping[placeholder] = val
                scrubbed = scrubbed.replace(val, placeholder)
                self.total_redactions += 1
                self.redaction_counts["CREDIT_CARD"] += 1

        # 4. Redact Phone Numbers
        for match in PHONE_REGEX.finditer(scrubbed):
            val = match.group(0)
            # Avoid redacting simple dates like 2026-08-12
            if not re.match(r"^\d{4}-\d{2}-\d{2}$", val.strip()):
                placeholder = get_placeholder("PHONE")
                mapping[placeholder] = val
                scrubbed = scrubbed.replace(val, placeholder)
                self.total_redactions += 1
                self.redaction_counts["PHONE"] += 1

        # 5. Redact Addresses
        for match in ADDRESS_REGEX.finditer(scrubbed):
            val = match.group(0)
            placeholder = get_placeholder("ADDRESS")
            mapping[placeholder] = val
            scrubbed = scrubbed.replace(val, placeholder)
            self.total_redactions += 1
            self.redaction_counts["ADDRESS"] += 1

        if mapping:
            try:
                from app.security.audit_logger import log_security_event
                log_security_event("PII_REDACTED", {"redaction_count": len(mapping), "categories": list(counter.keys())})
            except Exception:
                pass

        return scrubbed, mapping

    def rehydrate_text(self, text: str, mapping: Dict[str, str]) -> str:
        """Replace redaction placeholders back with their original values."""
        if not text or not mapping:
            return text
        result = text
        for placeholder, original in mapping.items():
            result = result.replace(placeholder, original)
        return result

    def sanitize_thread(self, thread: dict) -> Tuple[dict, Dict[str, str]]:
        """
        Sanitize an entire thread dict before sending to LLMs.
        Returns a scrubbed copy of the thread and the combined mapping dict.
        """
        scrubbed = dict(thread)
        combined_mapping: Dict[str, str] = {}

        # Sanitize subject
        if "subject" in scrubbed and scrubbed["subject"]:
            clean_subj, map_subj = self.sanitize_text(scrubbed["subject"])
            scrubbed["subject"] = clean_subj
            combined_mapping.update(map_subj)

        # Sanitize message bodies
        if "messages" in scrubbed and isinstance(scrubbed["messages"], list):
            clean_msgs = []
            for msg in scrubbed["messages"]:
                clean_msg = dict(msg)
                if "body" in clean_msg and clean_msg["body"]:
                    clean_body, map_body = self.sanitize_text(clean_msg["body"])
                    clean_msg["body"] = clean_body
                    combined_mapping.update(map_body)
                clean_msgs.append(clean_msg)
            scrubbed["messages"] = clean_msgs

        return scrubbed, combined_mapping


# Global sanitizer instance
_sanitizer = PIISanitizer()

def sanitize_text(text: str) -> Tuple[str, Dict[str, str]]:
    return _sanitizer.sanitize_text(text)

def rehydrate_text(text: str, mapping: Dict[str, str]) -> str:
    return _sanitizer.rehydrate_text(text, mapping)

def sanitize_thread(thread: dict) -> Tuple[dict, Dict[str, str]]:
    return _sanitizer.sanitize_thread(thread)

def get_redaction_metrics() -> dict:
    return {
        "total_redactions": _sanitizer.total_redactions,
        "counts": dict(_sanitizer.redaction_counts),
    }
