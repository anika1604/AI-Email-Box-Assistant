"""
Security & Privacy Router
Phase 3 - Security, PII, Privacy

Endpoints:
    GET /security/audit           - Real-time PII redaction metrics & audit log
    GET /security/privacy-policy  - Compliance & security privacy statement
"""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.security.audit_logger import get_audit_logs, get_security_summary
try:
    import pii_sanitizer as pii
except ImportError:
    from tasks import pii_sanitizer as pii

router = APIRouter(prefix="/security", tags=["security"])


@router.get(
    "/audit",
    summary="Get security audit log & PII redaction metrics",
)
def get_audit() -> JSONResponse:
    """
    Return real-time security audit metrics, PII redaction counts,
    and event logs.
    """
    summary = get_security_summary()
    redaction_metrics = pii.get_redaction_metrics()
    logs = get_audit_logs(limit=20)

    return JSONResponse(
        {
            "security_summary": summary,
            "pii_redaction_metrics": redaction_metrics,
            "recent_audit_logs": logs,
        }
    )


@router.get(
    "/privacy-policy",
    summary="Privacy & Security policy compliance statement",
)
def get_privacy_policy() -> JSONResponse:
    """
    Return the privacy policy compliance specification.
    """
    return JSONResponse(
        {
            "policy_version": "2026.1",
            "data_minimization": "Strict PII scrubbing before any external LLM prompt construction",
            "redacted_categories": [
                "Social Security Numbers (SSN)",
                "Credit Card / Financial Numbers",
                "API Keys, Bearer Tokens & Secrets",
                "Phone Numbers",
                "Street Addresses",
            ],
            "third_party_llm_policy": "Zero raw PII transmitted to third-party APIs (OpenAI)",
            "encryption_at_rest": "AES-256 / SHA-256 for OAuth refresh tokens",
        }
    )
