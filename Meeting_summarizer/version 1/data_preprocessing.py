"""
Data Preprocessing for Meeting Summarization
Fixed for QMSum dataset field names
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logging.getLogger().setLevel(logging.INFO)
logger = logging.getLogger(__name__)


class MeetingPreprocessor:
    """
    Preprocess meeting transcripts and summaries
    """
    
    def __init__(self):
        # Disfluency patterns to remove
        self.disfluencies = [
            r'\{disfmarker\}',
            r'\{pause\}',
            r'\{vocalsound\}',
            r'\{nonvocalsound\}',
            r'\{laugh\}',
            r'\{cough\}',
            r'\{lipsmack\}',
            r'\{breath\}',
            r'um+',
            r'uh+',
            r'er+',
            r'ah+',
        ]
        
    def clean_text(self, text: str, remove_disfluencies: bool = True) -> str:
        """
        Clean text by removing disfluencies and normalizing
        
        Args:
            text: Raw text
            remove_disfluencies: Whether to remove disfluency markers
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove disfluency markers
        if remove_disfluencies:
            for pattern in self.disfluencies:
                text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def format_transcript(self, meeting_transcripts: List[Dict]) -> str:
        """
        Format meeting transcripts into readable text
        
        Args:
            meeting_transcripts: List of {speaker, content} dicts
            
        Returns:
            Formatted transcript string
        """
        lines = []
        
        for utterance in meeting_transcripts:
            speaker = utterance.get('speaker', 'Unknown')
            content = utterance.get('content', '')
            
            # Clean content
            content = self.clean_text(content)
            
            if content:  # Only add non-empty utterances
                lines.append(f"{speaker}: {content}")
        
        return "\n".join(lines)
    
    def extract_utterances(self, meeting_transcripts: List[Dict]) -> List[Dict]:
        """
        Extract and clean individual utterances
        
        Args:
            meeting_transcripts: List of {speaker, content} dicts
            
        Returns:
            List of cleaned utterances with metadata
        """
        utterances = []
        
        for idx, utterance in enumerate(meeting_transcripts):
            speaker = utterance.get('speaker', 'Unknown')
            content = utterance.get('content', '')
            
            # Clean content
            cleaned_content = self.clean_text(content)
            
            if cleaned_content:
                utterances.append({
                    'utterance_id': idx,
                    'speaker': speaker,
                    'content': cleaned_content,
                    'word_count': len(cleaned_content.split())
                })
        
        return utterances
    
    def process_qmsum_example(self, example: Dict) -> Dict:
        """
        Process a single QMSum example
        
        Args:
            example: Raw QMSum example
            
        Returns:
            Processed example with cleaned data
        """
        # Extract meeting transcripts
        meeting_transcripts = example.get('meeting_transcripts', [])
        
        # Format full transcript
        full_transcript = self.format_transcript(meeting_transcripts)
        
        # Extract utterances
        utterances = self.extract_utterances(meeting_transcripts)
        
        # Extract general summary
        general_query_list = example.get('general_query_list', [])
        general_summary = ""
        if general_query_list:
            general_summary = self.clean_text(general_query_list[0].get('answer', ''))
        
        # Extract specific queries
        specific_queries = []
        for query_item in example.get('specific_query_list', []):
            specific_queries.append({
                'query': self.clean_text(query_item.get('query', '')),
                'answer': self.clean_text(query_item.get('answer', '')),
                'relevant_spans': query_item.get('relevant_text_span', [])
            })
        
        # Extract topics
        topics = []
        for topic_item in example.get('topic_list', []):
            topics.append({
                'topic': self.clean_text(topic_item.get('topic', '')),
                'relevant_spans': topic_item.get('relevant_text_span', [])
            })
        
        # FIXED: Use 'topic' field from QMSum (this is the meeting ID)
        meeting_id = example.get('topic', 'unknown')
        
        processed = {
            'meeting_id': meeting_id,  # Correct field mapping
            'transcript': full_transcript,
            'utterances': utterances,
            'general_summary': general_summary,
            'specific_queries': specific_queries,
            'topics': topics,
            'num_utterances': len(utterances),
            'transcript_length': len(full_transcript.split()),
            'summary_length': len(general_summary.split()) if general_summary else 0
        }
        
        return processed
    
    def load_and_process_split(self, jsonl_file: Path) -> List[Dict]:
        """
        Load and process a JSONL file (train/val/test)
        
        Args:
            jsonl_file: Path to JSONL file
            
        Returns:
            List of processed examples
        """
        logger.info(f"Loading {jsonl_file}...")
        
        processed_examples = []
        
        with open(jsonl_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                try:
                    example = json.loads(line)
                    processed = self.process_qmsum_example(example)
                    processed_examples.append(processed)
                    
                    if line_num % 10 == 0:
                        logger.info(f"  Processed {line_num} meetings...")
                        
                except json.JSONDecodeError as e:
                    logger.error(f"Error parsing line {line_num}: {e}")
                except Exception as e:
                    logger.error(f"Error processing line {line_num}: {e}")
        
        logger.info(f"✅ Processed {len(processed_examples)} meetings from {jsonl_file.name}")
        return processed_examples
    
    def get_statistics(self, processed_examples: List[Dict]) -> Dict:
        """
        Get statistics for processed examples
        
        Args:
            processed_examples: List of processed examples
            
        Returns:
            Dictionary with statistics
        """
        if not processed_examples:
            return {}
        
        total = len(processed_examples)
        
        avg_utterances = sum(ex['num_utterances'] for ex in processed_examples) / total
        avg_transcript_len = sum(ex['transcript_length'] for ex in processed_examples) / total
        avg_summary_len = sum(ex['summary_length'] for ex in processed_examples) / total
        
        stats = {
            'num_examples': total,
            'avg_utterances_per_meeting': avg_utterances,
            'avg_transcript_length': avg_transcript_len,
            'avg_summary_length': avg_summary_len,
            'compression_ratio': avg_transcript_len / max(avg_summary_len, 1)
        }
        
        return stats
    
    def save_processed_data(self, processed_examples: List[Dict], output_file: Path):
        """
        Save processed data to JSON file
        
        Args:
            processed_examples: List of processed examples
            output_file: Output file path
        """
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(processed_examples, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✅ Saved {len(processed_examples)} examples to {output_file}")


def main():
    """
    Main preprocessing pipeline
    """
    import sys
    from pathlib import Path
    
    # Setup paths
    if len(sys.argv) > 1:
        data_dir = Path(sys.argv[1])
    else:
        data_dir = Path("data/qmsum")
    
    output_dir = Path("data/processed")
    
    print("\n" + "="*80)
    print("QMSum Data Preprocessing Pipeline")
    print("="*80)
    print(f"\nInput directory: {data_dir}")
    print(f"Output directory: {output_dir}")
    
    # Initialize preprocessor
    preprocessor = MeetingPreprocessor()
    
    # Process each split
    splits = ['train', 'val', 'test']
    
    for split in splits:
        print(f"\n{'='*80}")
        print(f"Processing {split.upper()} split")
        print(f"{'='*80}")
        
        input_file = data_dir / f"{split}.jsonl"
        output_file = output_dir / f"{split}_processed.json"
        
        if not input_file.exists():
            print(f"⚠️  File not found: {input_file}")
            continue
        
        # Load and process
        processed_examples = preprocessor.load_and_process_split(input_file)
        
        # Get statistics
        stats = preprocessor.get_statistics(processed_examples)
        
        print(f"\n📊 {split.upper()} Statistics:")
        print(f"  - Total meetings: {stats['num_examples']}")
        print(f"  - Avg utterances/meeting: {stats['avg_utterances_per_meeting']:.1f}")
        print(f"  - Avg transcript length: {stats['avg_transcript_length']:.0f} words")
        print(f"  - Avg summary length: {stats['avg_summary_length']:.0f} words")
        print(f"  - Compression ratio: {stats['compression_ratio']:.1f}x")
        
        # Save processed data
        preprocessor.save_processed_data(processed_examples, output_file)
        
        # Show sample meeting IDs
        if processed_examples:
            print(f"\n📝 Sample meeting IDs from {split}:")
            for i, example in enumerate(processed_examples[:5]):
                print(f"  {i+1}. {example['meeting_id']}")
    
    print("\n" + "="*80)
    print("✅ Preprocessing Complete!")
    print(f"📁 Processed data saved to: {output_dir}")
    print("="*80)


if __name__ == "__main__":
    main()