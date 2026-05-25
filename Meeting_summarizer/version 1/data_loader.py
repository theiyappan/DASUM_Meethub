"""
Data Loader for Meeting Summarization
Supports ICSI, QMSum, and AMI datasets
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import pandas as pd
from datasets import load_dataset
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MeetingDataLoader:
    """
    Load and manage meeting summarization datasets
    """
    
    def __init__(self, dataset_name: str, data_dir: Optional[Path] = None):
        """
        Initialize data loader
        
        Args:
            dataset_name: Name of dataset ('icsi', 'qmsum', 'ami')
            data_dir: Optional custom data directory
        """
        self.dataset_name = dataset_name.lower()
        self.data_dir = data_dir or Path("data") / self.dataset_name
        
        logger.info(f"Initializing {self.dataset_name.upper()} data loader")
        logger.info(f"Data directory: {self.data_dir}")
        
    def load_qmsum(self) -> Dict[str, List[Dict]]:
        """
        Load QMSum dataset from Hugging Face
        
        Returns:
            Dictionary with 'train', 'val', 'test' splits
        """
        logger.info("Loading QMSum dataset from Hugging Face...")
        
        try:
            # Load from Hugging Face datasets
            dataset = load_dataset("yale-nlp/qmsum", trust_remote_code=True)
            
            data = {
                'train': [],
                'val': [],
                'test': []
            }
            
            # Process each split
            for split_name, split_data in dataset.items():
                split_key = 'val' if split_name == 'validation' else split_name
                
                for example in split_data:
                    processed_example = {
                        'meeting_id': example.get('meeting_id', ''),
                        'transcript': example.get('transcript', ''),
                        'query': example.get('query', ''),
                        'summary': example.get('summary', ''),
                        'domain': example.get('domain', 'unknown')
                    }
                    data[split_key].append(processed_example)
            
            logger.info(f"✅ Loaded QMSum: Train={len(data['train'])}, Val={len(data['val'])}, Test={len(data['test'])}")
            return data
            
        except Exception as e:
            logger.error(f"❌ Error loading QMSum: {e}")
            return self._load_qmsum_local()
    
    def _load_qmsum_local(self) -> Dict[str, List[Dict]]:
        """
        Load QMSum from local JSON files (fallback)
        """
        logger.info("Loading QMSum from local files...")
        
        data = {'train': [], 'val': [], 'test': []}
        
        for split in ['train', 'val', 'test']:
            json_path = self.data_dir / f"{split}.json"
            
            if json_path.exists():
                with open(json_path, 'r', encoding='utf-8') as f:
                    data[split] = json.load(f)
                logger.info(f"Loaded {len(data[split])} examples from {split} split")
            else:
                logger.warning(f"File not found: {json_path}")
        
        return data
    
    def load_icsi(self) -> Dict[str, List[Dict]]:
        """
        Load ICSI Meeting Corpus
        
        Returns:
            Dictionary with 'train', 'val', 'test' splits
        """
        logger.info("Loading ICSI dataset...")
        
        # Try loading from Hugging Face first
        try:
            dataset = load_dataset("ami", "headset-mix", trust_remote_code=True)
            
            data = {'train': [], 'val': [], 'test': []}
            
            for split_name, split_data in dataset.items():
                split_key = 'val' if split_name == 'validation' else split_name
                
                for example in split_data:
                    processed_example = {
                        'meeting_id': example.get('meeting_id', ''),
                        'transcript': self._format_transcript(example.get('words', [])),
                        'summary': example.get('extractive_summary', '') or example.get('abstract', ''),
                        'speakers': example.get('speakers', []),
                        'dialogue_acts': example.get('dialogue_acts', [])
                    }
                    data[split_key].append(processed_example)
            
            logger.info(f"✅ Loaded ICSI: Train={len(data['train'])}, Val={len(data['val'])}, Test={len(data['test'])}")
            return data
            
        except Exception as e:
            logger.warning(f"Could not load from Hugging Face: {e}")
            return self._load_icsi_local()
    
    def _load_icsi_local(self) -> Dict[str, List[Dict]]:
        """
        Load ICSI from local files (fallback)
        """
        logger.info("Loading ICSI from local directory...")
        
        data = {'train': [], 'val': [], 'test': []}
        
        # Look for transcript files
        transcript_dir = self.data_dir / "transcripts"
        summary_dir = self.data_dir / "summaries"
        
        if not transcript_dir.exists():
            logger.error(f"ICSI transcript directory not found: {transcript_dir}")
            return data
        
        # Load all meeting files
        transcript_files = list(transcript_dir.glob("*.txt"))
        logger.info(f"Found {len(transcript_files)} transcript files")
        
        for transcript_file in transcript_files:
            meeting_id = transcript_file.stem
            
            # Read transcript
            with open(transcript_file, 'r', encoding='utf-8') as f:
                transcript = f.read()
            
            # Read summary if exists
            summary_file = summary_dir / f"{meeting_id}_summary.txt"
            summary = ""
            if summary_file.exists():
                with open(summary_file, 'r', encoding='utf-8') as f:
                    summary = f.read()
            
            example = {
                'meeting_id': meeting_id,
                'transcript': transcript,
                'summary': summary
            }
            
            # Simple split: 70-15-15
            idx = len(data['train']) + len(data['val']) + len(data['test'])
            if idx % 10 < 7:
                data['train'].append(example)
            elif idx % 10 < 8.5:
                data['val'].append(example)
            else:
                data['test'].append(example)
        
        logger.info(f"✅ Loaded ICSI: Train={len(data['train'])}, Val={len(data['val'])}, Test={len(data['test'])}")
        return data
    
    def _format_transcript(self, words: List[Dict]) -> str:
        """
        Format word list into readable transcript
        
        Args:
            words: List of word dictionaries with 'word' and 'speaker' keys
            
        Returns:
            Formatted transcript string
        """
        if not words:
            return ""
        
        transcript_lines = []
        current_speaker = None
        current_utterance = []
        
        for word_info in words:
            speaker = word_info.get('speaker', 'Unknown')
            word = word_info.get('word', '')
            
            if speaker != current_speaker:
                # New speaker
                if current_utterance:
                    transcript_lines.append(f"{current_speaker}: {' '.join(current_utterance)}")
                current_speaker = speaker
                current_utterance = [word]
            else:
                current_utterance.append(word)
        
        # Add last utterance
        if current_utterance:
            transcript_lines.append(f"{current_speaker}: {' '.join(current_utterance)}")
        
        return "\n".join(transcript_lines)
    
    def load_ami(self) -> Dict[str, List[Dict]]:
        """
        Load AMI Meeting Corpus
        
        Returns:
            Dictionary with 'train', 'val', 'test' splits
        """
        logger.info("Loading AMI dataset...")
        
        try:
            dataset = load_dataset("ami", "headset-mix", trust_remote_code=True)
            
            data = {'train': [], 'val': [], 'test': []}
            
            for split_name, split_data in dataset.items():
                split_key = 'val' if split_name == 'validation' else split_name
                
                for example in split_data:
                    processed_example = {
                        'meeting_id': example.get('meeting_id', ''),
                        'transcript': self._format_transcript(example.get('words', [])),
                        'summary': example.get('abstractive_summary', ''),
                        'extractive_summary': example.get('extractive_summary', ''),
                        'action_items': example.get('actions', []),
                        'decisions': example.get('decisions', []),
                        'speakers': example.get('speakers', [])
                    }
                    data[split_key].append(processed_example)
            
            logger.info(f"✅ Loaded AMI: Train={len(data['train'])}, Val={len(data['val'])}, Test={len(data['test'])}")
            return data
            
        except Exception as e:
            logger.error(f"❌ Error loading AMI: {e}")
            return {'train': [], 'val': [], 'test': []}
    
    def load_data(self) -> Dict[str, List[Dict]]:
        """
        Load dataset based on dataset_name
        
        Returns:
            Dictionary with 'train', 'val', 'test' splits
        """
        if self.dataset_name == 'qmsum':
            return self.load_qmsum()
        elif self.dataset_name == 'icsi':
            return self.load_icsi()
        elif self.dataset_name == 'ami':
            return self.load_ami()
        else:
            raise ValueError(f"Unknown dataset: {self.dataset_name}")
    
    def get_statistics(self, data: Dict[str, List[Dict]]) -> pd.DataFrame:
        """
        Get dataset statistics
        
        Args:
            data: Dataset dictionary
            
        Returns:
            DataFrame with statistics
        """
        stats = []
        
        for split, examples in data.items():
            if not examples:
                continue
                
            total = len(examples)
            avg_transcript_len = sum(len(ex['transcript'].split()) for ex in examples) / total
            avg_summary_len = sum(len(ex.get('summary', '').split()) for ex in examples) / total
            
            stats.append({
                'Split': split.capitalize(),
                'Examples': total,
                'Avg Transcript Length': f"{avg_transcript_len:.0f} words",
                'Avg Summary Length': f"{avg_summary_len:.0f} words",
                'Compression Ratio': f"{avg_transcript_len / max(avg_summary_len, 1):.1f}x"
            })
        
        return pd.DataFrame(stats)
    
    def save_to_disk(self, data: Dict[str, List[Dict]], output_dir: Path):
        """
        Save dataset to disk in JSON format
        
        Args:
            data: Dataset dictionary
            output_dir: Output directory
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        for split, examples in data.items():
            output_file = output_dir / f"{split}.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(examples, f, indent=2, ensure_ascii=False)
            logger.info(f"✅ Saved {len(examples)} examples to {output_file}")


# Example usage
if __name__ == "__main__":
    import sys
    
    # Test QMSum loader
    print("\n" + "="*80)
    print("Testing QMSum Data Loader")
    print("="*80)
    
    qmsum_loader = MeetingDataLoader("qmsum")
    qmsum_data = qmsum_loader.load_data()
    
    # Print statistics
    print("\nQMSum Statistics:")
    print(qmsum_loader.get_statistics(qmsum_data))
    
    # Show example
    if qmsum_data['train']:
        example = qmsum_data['train'][0]
        print("\n📝 Example from QMSum:")
        print(f"Meeting ID: {example['meeting_id']}")
        print(f"Transcript (first 200 chars): {example['transcript'][:200]}...")
        print(f"Query: {example.get('query', 'N/A')}")
        print(f"Summary: {example['summary'][:200]}...")
    
    # Test ICSI loader
    print("\n" + "="*80)
    print("Testing ICSI Data Loader")
    print("="*80)
    
    icsi_loader = MeetingDataLoader("icsi")
    icsi_data = icsi_loader.load_data()
    
    print("\nICSI Statistics:")
    print(icsi_loader.get_statistics(icsi_data))
