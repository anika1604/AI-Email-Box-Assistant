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


# --- tool function tests (deterministic, no API key needed) ---

from src.tools import check_sender_domain, is_reply_expected, parse_deadline  # noqa: E402


def test_parse_deadline_finds_eod():
    result = parse_deadline("Please sign off by EOD Friday.")
    assert result["deadline_found"] is True


def test_parse_deadline_ignores_vague_week_mentions():
    # "this week" alone (no by/before/due) shouldn't count as a hard deadline —
    # newsletters say this constantly and it was a false positive before the fix.
    result = parse_deadline("This week: some tips for remote teams.")
    assert result["deadline_found"] is False


def test_parse_deadline_catches_qualified_week_mention():
    result = parse_deadline("We need this by this week please.")
    assert result["deadline_found"] is True


def test_check_sender_domain_internal_vs_external():
    assert check_sender_domain("someone@acmecorp.com")["is_internal"] is True
    assert check_sender_domain("someone@othercorp.com")["is_internal"] is False


def test_is_reply_expected_catches_please_with_filler_words():
    # regression test: "please also share" was missed before the fix because
    # the old regex required "please" to be immediately followed by the verb
    result = is_reply_expected("Please also share the updated deck by Sunday.")
    assert result["reply_expected"] is True


def test_is_reply_expected_false_for_informational_text():
    result = is_reply_expected("Read the full article on our blog.")
    assert result["reply_expected"] is False