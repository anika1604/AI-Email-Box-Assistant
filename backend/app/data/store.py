"""
In-memory data store backed by mock_data/threads.json.

────────────────────────────────────────────────────────────
SWAP POINT
────────────────────────────────────────────────────────────
To replace mock JSON with a real database:

1. Install your DB driver (e.g. asyncpg, motor, sqlalchemy).
2. Replace the body of each function below with async DB calls.
3. The router layer requires zero changes — it only ever calls
   get_all(), get_by_id(), and update_draft().
────────────────────────────────────────────────────────────
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from app.models import EmailThread

# Path to the shared mock data file
_MOCK_FILE = Path(__file__).parent.parent.parent / "mock_data" / "threads.json"

# In-memory store: { thread_id -> EmailThread }
_store: dict[str, EmailThread] = {}


def _load() -> None:
    """Parse threads.json into the in-memory store on first use."""
    raw: list[dict] = json.loads(_MOCK_FILE.read_text(encoding="utf-8"))
    for item in raw:
        thread = EmailThread.model_validate(item)
        _store[thread.thread_id] = thread


def _ensure_loaded() -> None:
    if not _store:
        _load()


# ---------------------------------------------------------------------------
# Public interface (the only API the router layer touches)
# ---------------------------------------------------------------------------


def get_all() -> list[EmailThread]:
    """Return all threads, ordered by thread_id."""
    _ensure_loaded()
    return list(_store.values())


def get_by_id(thread_id: str) -> Optional[EmailThread]:
    """Return a single thread or None if not found."""
    _ensure_loaded()
    return _store.get(thread_id)


def update_draft(thread_id: str, draft_reply: str) -> Optional[EmailThread]:
    """
    Update the draft_reply field on a thread and return the updated object.
    Returns None if the thread does not exist.
    """
    _ensure_loaded()
    thread = _store.get(thread_id)
    if thread is None:
        return None
    # Pydantic v2: model_copy(update=...) returns a new validated instance
    updated = thread.model_copy(update={"draft_reply": draft_reply})
    _store[thread_id] = updated
    return updated
