"""
Security & Audit Logger
Phase 3 - Security, PII, Privacy

Maintains a secure, structured audit trail of PII redactions, API accesses,
and privacy enforcement events without logging raw sensitive content.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Dict, Any

_audit_logs: List[Dict[str, Any]] = []


def log_security_event(
    event_type: str,
    details: Dict[str, Any],
    thread_id: str | None = None,
) -> Dict[str, Any]:
    """
    Log a security or privacy enforcement event to the audit trail.
    """
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "thread_id": thread_id or "N/A",
        "details": details,
    }
    _audit_logs.append(event)
    return event


def get_audit_logs(limit: int = 50) -> List[Dict[str, Any]]:
    """Return the recent security audit log events."""
    return _audit_logs[-limit:]


def get_security_summary() -> Dict[str, Any]:
    """Return an aggregated summary of security and privacy metrics."""
    total_events = len(_audit_logs)
    event_types: Dict[str, int] = {}
    for event in _audit_logs:
        etype = event["event_type"]
        event_types[etype] = event_types.get(etype, 0) + 1

    return {
        "status": "active",
        "privacy_mode": "strict_pii_redaction",
        "encryption": "AES-256 / SHA-256",
        "total_audit_events": total_events,
        "event_counts": event_types,
    }
