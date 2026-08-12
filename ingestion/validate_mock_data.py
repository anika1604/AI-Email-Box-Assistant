import os
import json
import argparse
from schema import validate_schema

def main():
    parser = argparse.ArgumentParser(description="Validate shared mock data threads against Phase 0 contract.")
    parser.add_argument("--path", type=str, help="Path to threads.json")
    args = parser.parse_args()

    # Determine path
    target_path = args.path
    if not target_path:
        # Try repo root first (if we are in ingestion/)
        root_path = os.path.join(os.path.dirname(__file__), "..", "shared", "mock-data", "threads.json")
        local_path = os.path.join(os.path.dirname(__file__), "shared", "mock-data", "threads.json")
        
        if os.path.exists(root_path):
            target_path = root_path
        elif os.path.exists(local_path):
            target_path = local_path
        else:
            print("Error: Could not find shared/mock-data/threads.json automatically. Please use --path.")
            exit(1)
            
    print(f"Reading mock data from: {target_path}")
    
    if not os.path.exists(target_path):
        print(f"Error: File not found at {target_path}")
        exit(1)
        
    try:
        with open(target_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error reading JSON from {target_path}: {e}")
        exit(1)
        
    if not isinstance(data, list):
        print("Error: JSON root must be a list of threads.")
        exit(1)
        
    for i, thread in enumerate(data):
        thread_id = thread.get("thread_id", f"index_{i}")
        try:
            validate_schema(thread)
        except AssertionError as e:
            print(f"Thread {thread_id} failed: {e}")
            exit(1)
            
    print(f"OK — {len(data)} threads valid")
    exit(0)

if __name__ == "__main__":
    main()
