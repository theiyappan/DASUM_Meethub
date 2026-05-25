import os
import json
import pandas as pd
import glob

# --- CONFIGURATION ---
BASE_DIR = r"I:\Code\Projects\Meeting_summarizer\data"
OUTPUT_DIR = os.path.join(BASE_DIR, "unified")
os.makedirs(OUTPUT_DIR, exist_ok=True)

INSTRUCTION = "Summarize meeting outcomes, decisions, and action items for this query: "
DEFAULT_QUERY = "Summarize the key discussions and decisions of this meeting."

# --- PARSER FUNCTIONS ---

def parse_qmsum(file_path):
    """Parses QMSum JSONL files safely"""
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            item = json.loads(line)
            # Safely get speaker tags
            context = " ".join([f"<{u.get('speaker', 'Unknown')}> {u.get('content', '')}" for u in item.get('meeting_transcripts', [])])
            
            queries = item.get('specific_query_list', []) + item.get('general_query_list', [])
            # Safe domain check
            domain = item.get('meeting_domain', item.get('domain', 'general'))
            
            for idx, q in enumerate(queries):
                data.append({
                    "id": f"qmsum_{domain}_{idx}",
                    "instruction": INSTRUCTION,
                    "query": q.get('query', ''),
                    "context": context,
                    "summary": q.get('answer', '')
                })
    return data

def parse_ami(file_path):
    """Parses AMI CSV files"""
    data = []
    df = pd.read_csv(file_path)
    for idx, row in df.iterrows():
        data.append({
            "id": f"ami_{idx}",
            "instruction": INSTRUCTION,
            "query": DEFAULT_QUERY,
            "context": str(row['dialogue']),
            "summary": str(row['summary'])
        })
    return data

def parse_dialogsum(file_path):
    """Parses DialogSum JSONL handling test set variations"""
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            item = json.loads(line)
            
            # DialogSum test sets use summary1, summary2, etc. We take the first one.
            summary = item.get('summary', item.get('summary1', ''))
            
            data.append({
                "id": f"dialogsum_{item.get('fname', item.get('id', ''))}",
                "instruction": INSTRUCTION,
                "query": "Summarize the key discussions and decisions of this dialogue.",
                "context": item.get('dialogue', ''),
                "summary": summary
            })
    return data

def parse_meetingbank(file_path):
    """Parses MeetingBank files line-by-line (handling pseudo-JSONL)"""
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for idx, line in enumerate(f):
            if not line.strip(): continue
            try:
                item = json.loads(line)
                context = item.get('source', item.get('transcript', ''))
                summary = item.get('summary', '')
                data.append({
                    "id": f"meetingbank_{idx}",
                    "instruction": INSTRUCTION,
                    "query": DEFAULT_QUERY,
                    "context": context,
                    "summary": summary
                })
            except json.JSONDecodeError:
                continue # Skip broken lines if any
    return data

def parse_elitr(transcript_dir, minute_dir):
    """Parses ELITR JSON files by matching base filenames"""
    data = []
    # Grab all minute files
    minute_files = glob.glob(os.path.join(minute_dir, "*.json"))
    
    for m_path in minute_files:
        m_filename = os.path.basename(m_path)
        
        # Extract the base ID (e.g., 'meeting_en_dev_002' from 'meeting_en_dev_002_ORIG.json')
        base_id = m_filename.split('_GENER')[0].split('_ORIG')[0].replace('.json', '')
        t_path = os.path.join(transcript_dir, f"{base_id}.json")
        
        if os.path.exists(t_path):
            try:
                with open(t_path, 'r', encoding='utf-8') as tf, open(m_path, 'r', encoding='utf-8') as mf:
                    t_json = json.load(tf)
                    m_json = json.load(mf)
                    
                    # Convert ELITR Transcripts to readable string
                    if isinstance(t_json, list):
                        context_parts = []
                        for item in t_json:
                            if isinstance(item, dict):
                                speaker = item.get('speaker', item.get('id', 'Unknown'))
                                text = item.get('text', item.get('utterance', str(item)))
                                context_parts.append(f"<{speaker}> {text}")
                            else:
                                context_parts.append(str(item))
                        context = " ".join(context_parts)
                    else:
                        context = json.dumps(t_json)
                        
                    # Convert ELITR Minutes to readable string
                    if isinstance(m_json, list):
                        # Flatten list items or dict text properties
                        summary = " ".join([str(item.get('text', str(item))) if isinstance(item, dict) else str(item) for item in m_json])
                    elif isinstance(m_json, dict):
                        summary = json.dumps(m_json)
                    else:
                        summary = str(m_json)
                        
                data.append({
                    "id": f"elitr_{m_filename.replace('.json', '')}",
                    "instruction": INSTRUCTION,
                    "query": DEFAULT_QUERY,
                    "context": context,
                    "summary": summary
                })
            except Exception as e:
                pass # Skip silently if a specific JSON is malformed
    return data

# --- THE GREAT UNIFICATION ---

def build_split(split_name, config):
    print(f"\n[*] Building {split_name.upper()} split...")
    unified_data = []
    
    for dataset_name, file_path, parser in config:
        if os.path.exists(file_path):
            try:
                print(f"    -> Parsing {dataset_name} ({file_path})...")
                parsed = parser(file_path)
                unified_data.extend(parsed)
            except Exception as e:
                print(f"    [!] Error parsing {dataset_name}: {e}")
        else:
            print(f"    [!] File not found: {file_path}")
            
    # Save to unified JSONL
    out_path = os.path.join(OUTPUT_DIR, f"unified_{split_name}.jsonl")
    with open(out_path, 'w', encoding='utf-8') as f:
        for item in unified_data:
            f.write(json.dumps(item) + "\n")
            
    print(f"[*] Done! Total {split_name} samples: {len(unified_data)}")

if __name__ == "__main__":
    print("=== STARTING THE GREAT UNIFICATION ===")
    
    # 1. TRAIN SPLIT
    train_config = [
        ("QMSum", os.path.join(BASE_DIR, "qmsum", "train.jsonl"), parse_qmsum),
        ("AMI", os.path.join(BASE_DIR, "ami", "train.csv"), parse_ami),
        ("DialogSum", os.path.join(BASE_DIR, "dialogsum", "dialogsum.train.jsonl"), parse_dialogsum),
        ("MeetingBank", os.path.join(BASE_DIR, "meetingbank", "train.json"), parse_meetingbank)
    ]
    build_split("train", train_config)
    
    # 2. VALIDATION SPLIT
    val_config = [
        ("QMSum", os.path.join(BASE_DIR, "qmsum", "val.jsonl"), parse_qmsum),
        ("AMI", os.path.join(BASE_DIR, "ami", "validation.csv"), parse_ami),
        ("DialogSum", os.path.join(BASE_DIR, "dialogsum", "dialogsum.dev.jsonl"), parse_dialogsum),
        ("MeetingBank", os.path.join(BASE_DIR, "meetingbank", "validation.json"), parse_meetingbank)
    ]
    build_split("val", val_config)
    
    # 3. TEST SPLIT
    test_config = [
        ("QMSum", os.path.join(BASE_DIR, "qmsum", "test.jsonl"), parse_qmsum),
        ("AMI", os.path.join(BASE_DIR, "ami", "test.csv"), parse_ami),
        ("DialogSum", os.path.join(BASE_DIR, "dialogsum", "dialogsum.test.jsonl"), parse_dialogsum),
        ("MeetingBank", os.path.join(BASE_DIR, "meetingbank", "test.json"), parse_meetingbank)
    ]
    build_split("test", test_config)
    
    # 4. ELITR (Adding entirely to Train split to bulk up the model's structure learning)
    print("\n[*] Parsing ELITR (Adding to Train split)...")
    t_dir = os.path.join(BASE_DIR, "elitr", "transcript")
    m_dir = os.path.join(BASE_DIR, "elitr", "minute")
    
    if os.path.exists(t_dir) and os.path.exists(m_dir):
        elitr_data = parse_elitr(t_dir, m_dir)
        
        if elitr_data:
            out_path = os.path.join(OUTPUT_DIR, "unified_train.jsonl")
            with open(out_path, 'a', encoding='utf-8') as f:
                for item in elitr_data:
                    f.write(json.dumps(item) + "\n")
            print(f"[*] Added {len(elitr_data)} ELITR samples to unified_train.jsonl.")
        else:
            print("[!] ELITR found, but no matching transcript/minute pairs were extracted.")
    
    print("\n=== UNIFICATION COMPLETE! ===")
    print(f"Check the '{OUTPUT_DIR}' folder for your master datasets.")