"""
Quick Fix Script for Meeting ID Issue
Run this to diagnose and fix the preprocessing
"""

import json
from pathlib import Path

print("\n" + "="*80)
print("DIAGNOSTIC CHECK")
print("="*80)

# Step 1: Check raw data
print("\n1. Checking raw JSONL file...")
jsonl_path = Path("data/qmsum/val.jsonl")

if not jsonl_path.exists():
    print(f"❌ File not found: {jsonl_path}")
    print("   Please check your data directory structure")
    exit(1)

with open(jsonl_path, 'r', encoding='utf-8') as f:
    first_line = f.readline()
    sample = json.loads(first_line)

print(f"✅ Raw JSONL file found")
print(f"\nAvailable fields in raw data:")
for key in sample.keys():
    print(f"  - {key}")

print(f"\nMeeting ID field:")
if 'topic' in sample:
    print(f"  ✅ 'topic' field exists: {sample['topic']}")
elif 'meeting_id' in sample:
    print(f"  ✅ 'meeting_id' field exists: {sample['meeting_id']}")
else:
    print(f"  ❌ Neither 'topic' nor 'meeting_id' found!")
    print(f"  Available fields: {list(sample.keys())}")

# Step 2: Check processed data
print("\n2. Checking processed file...")
processed_path = Path("data/processed/val_processed.json")

if not processed_path.exists():
    print(f"⚠️  Processed file not found: {processed_path}")
    print("   Run: python data_preprocessing.py data/qmsum")
else:
    with open(processed_path, 'r', encoding='utf-8') as f:
        processed = json.load(f)
    
    first_meeting = processed[0]
    print(f"✅ Processed file found")
    print(f"\nFirst meeting ID in processed data: {first_meeting.get('meeting_id', 'NOT FOUND')}")
    
    if first_meeting.get('meeting_id') == 'unknown':
        print(f"\n❌ PROBLEM IDENTIFIED!")
        print(f"   Meeting IDs are 'unknown' - preprocessing script has wrong field name")
        print(f"\n🔧 FIX:")
        print(f"   Edit data_preprocessing.py")
        print(f"   Find: meeting_id = example.get('meeting_id', 'unknown')")
        print(f"   Change to: meeting_id = example.get('topic', 'unknown')")
        print(f"\n   Then run:")
        print(f"   1. del data\\processed\\*.json")
        print(f"   2. python data_preprocessing.py data\\qmsum")

print("\n" + "="*80)
print("DIAGNOSIS COMPLETE")
print("="*80)
