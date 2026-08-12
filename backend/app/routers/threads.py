from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.data import store
from app.models import DraftUpdateRequest, EmailThread

router = APIRouter(prefix="/threads", tags=["threads"])


@router.get(
    "",
    response_model=list[EmailThread],
    summary="List all email threads",
    response_description="Array of all email thread objects",
)
def list_threads() -> list[EmailThread]:
    """
    Return all email threads.

    Backed by the in-memory mock store (see ``app/data/store.py``).
    Replace ``store.get_all()`` with a DB query when ready.
    """
    return store.get_all()


@router.get(
    "/{thread_id}",
    response_model=EmailThread,
    summary="Get a single email thread",
    responses={404: {"description": "Thread not found"}},
)
def get_thread(thread_id: str) -> EmailThread:
    """
    Return a single thread by its ``thread_id``.

    Returns **404** if the ID does not exist.
    """
    thread = store.get_by_id(thread_id)
    if thread is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Thread '{thread_id}' not found.",
        )
    return thread


@router.post(
    "/{thread_id}/draft",
    response_model=EmailThread,
    summary="Update the draft reply for a thread",
    responses={404: {"description": "Thread not found"}},
)
def update_draft(thread_id: str, body: DraftUpdateRequest) -> EmailThread:
    """
    Set (or overwrite) the ``draft_reply`` field on a thread.

    Returns the **full updated thread** so the frontend can refresh its state
    without a second GET call.
    """
    updated = store.update_draft(thread_id, body.draft_reply)
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Thread '{thread_id}' not found.",
        )
    return updated
