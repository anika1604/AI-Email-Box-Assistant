from __future__ import annotations

from typing import Optional, List, Literal

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Sub-models
# ---------------------------------------------------------------------------


class Message(BaseModel):
    """A single message within an email thread."""

    from_: str = Field(..., alias="from", serialization_alias="from")
    date: str
    body: str

    model_config = {"populate_by_name": True}


class Task(BaseModel):
    """An action item extracted from a thread."""

    description: str
    deadline: Optional[str] = None  # ISO 8601 datetime string or null


# ---------------------------------------------------------------------------
# Primary model
# ---------------------------------------------------------------------------


class EmailThread(BaseModel):
    """
    Canonical email thread object — the shared contract across all P1-P5 modules.
    """

    thread_id: str
    subject: str
    participants: List[str]
    messages: List[Message]

    # AI-populated fields (null until P2/P3 pipelines run)
    summary: Optional[str] = None
    importance: Optional[Literal["high", "medium", "low"]] = None
    importance_reason: Optional[str] = None
    tasks: List[Task] = []
    draft_reply: Optional[str] = None


# ---------------------------------------------------------------------------
# Request bodies
# ---------------------------------------------------------------------------


class DraftUpdateRequest(BaseModel):
    """Payload for POST /threads/{id}/draft."""

    draft_reply: str
