import json
from pathlib import Path

data_dir = Path("data/qmsum")

for split in ['train', 'val', 'test']:
    file_path = data_dir / f"{split}.jsonl"
    if file_path.exists():
        with open(file_path, 'r') as f:
            num = len(f.readlines())
        print(f"✅ {split}.jsonl: {num} meetings")
    else:
        print(f"❌ Missing: {split}.jsonl")
