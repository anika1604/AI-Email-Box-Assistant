"""
CLI verify script.

Run:
    python -m src.main

Loads shared/mock-data/threads.json, runs summarize_thread and
score_importance on the first 3 threads, prints results to console.
This is the "Verify" step from the prompt spec.
"""
import json
import sys
from pathlib import Path

from src.summarizer import score_importance, summarize_thread

MOCK_DATA_PATH = Path(__file__).resolve().parent.parent / "shared" / "mock-data" / "threads.json"


def load_mock_threads(path: Path = MOCK_DATA_PATH, limit: int = 3) -> list:
    if not path.exists():
        print(f"[ERROR] Mock data not found at {path}")
        print("Ask P1 to drop threads.json in shared/mock-data/, or use the sample provided.")
        sys.exit(1)

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    threads = data if isinstance(data, list) else data.get("threads", [])
    if not threads:
        print("[ERROR] No threads found in mock data.")
        sys.exit(1)

    return threads[:limit]


def main():
    threads = load_mock_threads(limit=3)

    print(f"Running summarization + importance scoring on {len(threads)} threads...\n")

    for thread in threads:
        print("=" * 70)
        print(f"Thread ID:  {thread.get('thread_id')}")
        print(f"Subject:    {thread.get('subject')}")

        summary = summarize_thread(thread)
        importance = score_importance(thread)

        print(f"\nSummary:    {summary}")
        print(f"Importance: {importance['importance'].upper()}")
        print(f"Reason:     {importance['reason']}")
        print()

    print("=" * 70)
    print("Done. If summaries/labels look sensible, this module is verified.")


if __name__ == "__main__":
    main()
