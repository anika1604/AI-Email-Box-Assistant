import json
import os
import random
import uuid
import argparse
from datetime import datetime, timedelta
from schema import validate_schema

def generate_mock_threads(count=15):
    threads = []
    
    subjects = [
        "Project Kickoff Meeting",
        "Q3 Roadmap Update",
        "Lunch today?",
        "Urgent: Server Down",
        "New design mockups",
        "Team offsite planning",
        "Weekly status report",
        "Action required: Update your password",
        "Welcome to the team!",
        "Re: Q3 Roadmap Update"
    ]
    
    participants_list = [
        ["alice@example.com", "bob@example.com"],
        ["charlie@example.com", "diana@example.com"],
        ["eve@example.com", "frank@example.com", "grace@example.com"],
        ["team@example.com", "manager@example.com"]
    ]
    
    bodies = [
        "Hi team, just wanted to check in on the progress for the upcoming release. Let me know if you need anything from my end.",
        "Can we reschedule our meeting to 3 PM? I have a conflict at 2.",
        "The latest numbers look great! Excellent work everyone.",
        "Please review the attached document and provide your feedback by EOD.",
        "I'll be out of office next week. Please direct any urgent issues to Sarah."
    ]

    for _ in range(count):
        thread_id = str(uuid.uuid4())
        subject = random.choice(subjects)
        participants = random.choice(participants_list)
        
        num_messages = random.randint(1, 4)
        messages = []
        base_date = datetime.now() - timedelta(days=random.randint(0, 10))
        
        for j in range(num_messages):
            msg_date = base_date + timedelta(hours=j*2)
            messages.append({
                "from": random.choice(participants),
                "date": msg_date.isoformat() + "Z",
                "body": random.choice(bodies)
            })
            
        threads.append({
            "thread_id": thread_id,
            "subject": subject,
            "participants": participants,
            "messages": messages,
            "summary": None,
            "importance": None,
            "importance_reason": None,
            "tasks": [],
            "draft_reply": None
        })
        
    return threads

def main():
    parser = argparse.ArgumentParser(description="Generate mock threads matching the Phase 0 contract schema.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for deterministic output (default: 42)")
    parser.add_argument("--count", type=int, default=15, help="Number of mock threads to generate (default: 15)")
    parser.add_argument("--out", type=str, default=os.path.join(os.path.dirname(__file__), "local-test-data", "threads.json"), help="Output JSON file path")
    args = parser.parse_args()

    random.seed(args.seed)

    output_file = args.out
    output_dir = os.path.dirname(os.path.abspath(output_file))
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    
    threads = generate_mock_threads(args.count)
    
    for t in threads:
        validate_schema(t)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(threads, f, indent=2)
        
    print(f"Generated {len(threads)} mock threads and saved to {output_file}")

if __name__ == "__main__":
    main()
