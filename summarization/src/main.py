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

        # return_debug=True surfaces the agentic trail (self-critique
        # corrections, tool calls) — great for demoing to judges.
        summary_debug = summarize_thread(thread, return_debug=True)
        importance = score_importance(thread, return_debug=True)

        print(f"\nSummary:    {summary_debug['summary']}")
        if summary_debug["was_corrected"]:
            print(f"  [self-critique corrected this summary — issues found: {summary_debug['issues_found']}]")

        print(f"\nImportance: {importance['importance'].upper()}")
        print(f"Reason:     {importance['reason']}")
        if importance.get("tool_calls"):
            print("  Tool calls made by the agent:")
            for call in importance["tool_calls"]:
                print(f"    - {call['tool']}({call['args']}) -> {call['result']}")
        print()

    print("=" * 70)
    print("Done. If summaries/labels look sensible, this module is verified.")


if __name__ == "__main__":
    main()