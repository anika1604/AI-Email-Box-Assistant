import os
import json
import argparse
from gmail_ingestion import get_recent_threads
from schema import validate_schema

def main():
    parser = argparse.ArgumentParser(description="Fetch threads from Gmail and validate them against the Phase 0 contract.")
    parser.add_argument("--max-threads", type=int, default=20, help="Maximum number of threads to fetch (default: 20)")
    parser.add_argument("--out", type=str, default=os.path.join(os.path.dirname(__file__), "local-test-data", "threads.json"), help="Output JSON file path")
    
    args = parser.parse_args()

    print(f"Fetching recent {args.max_threads} threads...")
    try:
        threads = get_recent_threads(max_threads=args.max_threads)
    except Exception as e:
        print(f"Error fetching threads: {e}")
        print("Please ensure credentials.json is present and valid.")
        return

    print(f"Fetched {len(threads)} threads. Validating schema...")
    
    for i, thread in enumerate(threads):
        try:
            validate_schema(thread)
        except AssertionError as e:
            print(f"Schema validation failed for thread at index {i}: {e}")
            return
            
    print(f"Validation passed. Saving to {args.out}...")
    
    output_dir = os.path.dirname(os.path.abspath(args.out))
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    
    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(threads, f, indent=2)
        
    print(f"Successfully wrote {len(threads)} real threads to {args.out}")

if __name__ == "__main__":
    main()
