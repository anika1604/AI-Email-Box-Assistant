"""
Verification script for AI Pipeline – Workstream 3

Loads 3 sample threads from shared/mock-data/threads.json, runs
extract_tasks() and draft_reply() on each, and validates the outputs.

Usage:
    python verify.py

Exit codes:
    0  – all checks passed
    1  – one or more checks failed
"""

import io
import json
import os
import re
import sys
from pathlib import Path

# Force UTF-8 output on Windows to avoid cp1252 encoding errors
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(
        sys.stdout.buffer, encoding="utf-8", errors="replace"
    )
    sys.stderr = io.TextIOWrapper(
        sys.stderr.buffer, encoding="utf-8", errors="replace"
    )
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")

# Ensure the ai-pipeline directory is importable
sys.path.insert(0, str(Path(__file__).resolve().parent))

from pipeline import extract_tasks, draft_reply  # noqa: E402

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

_repo_root = Path(__file__).resolve().parent.parent
MOCK_DATA = _repo_root / "mock_data" / "threads.json"
if not MOCK_DATA.exists():
    MOCK_DATA = _repo_root / "shared" / "mock-data" / "threads.json"

ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

BOLD = "\033[1m"
GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
RESET = "\033[0m"


def section(title: str) -> None:
    print(f"\n{'=' * 60}")
    print(f"{BOLD}{CYAN}{title}{RESET}")
    print(f"{'=' * 60}")


def ok(msg: str) -> None:
    print(f"  {GREEN}[PASS]{RESET} {msg}")


def fail(msg: str) -> None:
    print(f"  {RED}[FAIL]{RESET} {msg}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    # Load mock threads
    print(f"\n{BOLD}Loading mock threads from:{RESET} {MOCK_DATA}")
    with open(MOCK_DATA, "r", encoding="utf-8") as f:
        threads: list[dict] = json.load(f)
    print(f"  Found {len(threads)} thread(s).\n")

    passed = 0
    failed = 0

    for thread in threads:
        tid = thread["thread_id"]
        subject = thread["subject"]
        section(f"Thread: {tid} — {subject}")

        # ---- extract_tasks -------------------------------------------------
        print(f"\n  {BOLD}extract_tasks(){RESET}")
        tasks = extract_tasks(thread)

        # Check 1: return type is a list
        if isinstance(tasks, list):
            ok(f"Returned a list ({len(tasks)} task(s))")
            passed += 1
        else:
            fail(f"Expected list, got {type(tasks).__name__}")
            failed += 1
            tasks = []  # prevent cascading errors

        # Check 2: each task has the right shape
        for i, task in enumerate(tasks):
            desc = task.get("description", "")
            deadline = task.get("deadline")

            desc_ok = isinstance(desc, str) and len(desc) > 0
            deadline_ok = deadline is None or (
                isinstance(deadline, str) and ISO_DATE_RE.match(deadline)
            )

            if desc_ok and deadline_ok:
                ok(f"  Task {i + 1}: {desc[:60]}{'...' if len(desc) > 60 else ''}"
                   f"  [deadline: {deadline or 'none'}]")
                passed += 1
            else:
                fail(f"  Task {i + 1}: malformed — desc_ok={desc_ok}, "
                     f"deadline_ok={deadline_ok}, raw={task}")
                failed += 1

        # ---- draft_reply ----------------------------------------------------
        print(f"\n  {BOLD}draft_reply(){RESET}")
        draft = draft_reply(thread)

        # Check 3: return type is a non-empty string
        if isinstance(draft, str) and len(draft.strip()) > 0:
            ok(f"Returned a non-empty string ({len(draft)} chars)")
            passed += 1
        else:
            fail(f"Expected non-empty string, got {type(draft).__name__!r} "
                 f"(len={len(draft) if isinstance(draft, str) else 'N/A'})")
            failed += 1

        # Print the draft (indented for readability)
        print(f"\n  {BOLD}Draft preview:{RESET}")
        for line in draft.split("\n"):
            print(f"    | {line}")

    # ---- Summary -----------------------------------------------------------
    section("Verification Summary")
    total = passed + failed
    print(f"  Passed: {GREEN}{passed}/{total}{RESET}")
    print(f"  Failed: {RED}{failed}/{total}{RESET}")

    if failed > 0:
        print(f"\n  {RED}{BOLD}SOME CHECKS FAILED{RESET}\n")
        return 1
    else:
        print(f"\n  {GREEN}{BOLD}ALL CHECKS PASSED{RESET}\n")
        return 0


if __name__ == "__main__":
    sys.exit(main())
