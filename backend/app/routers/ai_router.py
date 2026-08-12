"""
AI processing router — wires the summarization + tasks pipelines into the backend.

Endpoints:
    POST /threads/{thread_id}/process   — run full AI pipeline on one thread
    POST /threads/process-all           — run full AI pipeline on all threads
"""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi import APIRouter, HTTPException, status

from app.data import store
from app.models import EmailThread

# ---------------------------------------------------------------------------
# Add sibling module paths so we can import from summarization/ and tasks/
# ---------------------------------------------------------------------------
_repo_root = Path(__file__).resolve().parent.parent.parent.parent  # backend/app/routers -> repo root
sys.path.insert(0, str(_repo_root / "summarization"))
sys.path.insert(0, str(_repo_root / "tasks"))

from src.summarizer import summarize_thread, score_importance  # noqa: E402
from pipeline import extract_tasks, draft_reply  # noqa: E402

router = APIRouter(prefix="/threads", tags=["ai"])


def _process_thread(thread: EmailThread) -> EmailThread:
    """Run the full AI pipeline on a single thread and update the store."""
    # Convert Pydantic model to plain dict for the AI functions
    thread_dict = thread.model_dump(by_alias=True)

    # 1. Summarize
    summary = summarize_thread(thread_dict)

    # 2. Score importance
    importance_result = score_importance(thread_dict)

    # 3. Extract tasks
    tasks = extract_tasks(thread_dict)

    # 4. Draft reply
    draft = draft_reply(thread_dict)

    # 5. Update the store with all AI-generated fields
    updated = store.update_ai_fields(
        thread.thread_id,
        summary=summary,
        importance=importance_result.get("importance"),
        importance_reason=importance_result.get("reason"),
        tasks=tasks,
        draft_reply=draft,
    )

    return updated


@router.post(
    "/{thread_id}/process",
    response_model=EmailThread,
    summary="Run AI pipeline on a single thread",
    responses={404: {"description": "Thread not found"}},
)
def process_thread(thread_id: str) -> EmailThread:
    """
    Run summarization, importance scoring, task extraction, and draft reply
    generation on the specified thread. Returns the enriched thread.
    """
    thread = store.get_by_id(thread_id)
    if thread is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Thread '{thread_id}' not found.",
        )
    return _process_thread(thread)


@router.post(
    "/process-all",
    response_model=list[EmailThread],
    summary="Run AI pipeline on all threads",
)
def process_all_threads() -> list[EmailThread]:
    """
    Run the full AI pipeline on every thread in the store.
    Returns the list of all enriched threads.
    """
    results = []
    for thread in store.get_all():
        enriched = _process_thread(thread)
        results.append(enriched)
    return results
