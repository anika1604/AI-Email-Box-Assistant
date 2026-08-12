# Gmail Ingestion Module (P1: Auth + Ingestion)

This module handles authenticating with the Gmail API via OAuth2, fetching real threads, parsing them, and strictly validating them against the agreed Phase 0 contract schema.

## IMPORTANT: Shared Mock Data Ownership

The shared mock data file located at `shared/mock-data/threads.json` is **owned by P3 (branch: ai-tasks)**. 
It is **read-only** for all other workstreams. Do not write to this file!

## How to test/generate mock data locally

The scripts `generate_mock_threads.py` and `fetch_and_validate.py` now write their output to a local, git-ignored directory by default:
`local-test-data/threads.json` (or `ingestion/local-test-data/threads.json`).

This prevents accidental overwrites of P3's shared mock file.

## Validating P3's shared mock data

To verify that the shared `mock-data/threads.json` file is still valid after updates by P3, you should run:
```bash
python validate_mock_data.py
```
This is a **read-only** script that loads P3's file, runs it through the strict schema assertions in `schema.py`, and reports whether it passes or fails. It will exit with a non-zero status if any thread violates the contract.
