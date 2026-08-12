"""
Basic tests that don't hit the OpenAI API — safe to run without a key.
Run with: pytest tests/
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.summarizer import _thread_to_text  # noqa: E402

SAMPLE_THREAD = {
    "thread_id": "t001",
    "subject": "Test subject",
    "messages": [
        {
            "message_id": "m1",
            "sender": "Alice",
            "timestamp": "2026-08-11T10:00:00Z",
            "body": "Please review this by Friday.",
        }
    ],
}


def test_thread_to_text_includes_subject_and_body():
    text = _thread_to_text(SAMPLE_THREAD)
    assert "Test subject" in text
    assert "Please review this by Friday." in text
    assert "Alice" in text


def test_thread_to_text_handles_missing_body_with_snippet():
    thread = {
        "subject": "S",
        "messages": [{"sender": "Bob", "timestamp": "t", "snippet": "short preview"}],
    }
    text = _thread_to_text(thread)
    assert "short preview" in text


def test_thread_to_text_handles_empty_messages():
    thread = {"subject": "Empty thread", "messages": []}
    text = _thread_to_text(thread)
    assert "Empty thread" in text
