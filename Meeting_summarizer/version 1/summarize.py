"""
Simple Command-Line Interface for Meeting Summarization
"""

import json
from pathlib import Path
import argparse
from baseline_summarizer import BaselineBARTSummarizer


def summarize_file(input_file: str, output_file: str = None):
    """
    Summarize a meeting from a text file
    
    Args:
        input_file: Path to input text file
        output_file: Optional output file path
    """
    # Read input
    with open(input_file, 'r', encoding='utf-8') as f:
        text = f.read()
    
    print(f"\n📄 Input file: {input_file}")
    print(f"📏 Input length: {len(text.split())} words")
    
    # Initialize summarizer
    print("\n🤖 Loading BART model...")
    summarizer = BaselineBARTSummarizer()
    
    # Generate summary
    print("✨ Generating summary...")
    summary = summarizer.summarize(text)
    
    print(f"\n{'='*80}")
    print("SUMMARY")
    print(f"{'='*80}")
    print(summary)
    print(f"{'='*80}")
    print(f"📏 Summary length: {len(summary.split())} words")
    print(f"📊 Compression: {len(text.split()) / len(summary.split()):.1f}x")
    
    # Save if output file specified
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(summary)
        print(f"\n✅ Summary saved to: {output_file}")


def summarize_meeting_id(meeting_id: str, data_dir: str = "data/processed"):
    """
    Summarize a specific meeting by ID
    
    Args:
        meeting_id: Meeting ID to summarize
        data_dir: Directory containing processed data
    """
    # Search for meeting in all splits
    data_path = Path(data_dir)
    
    meeting = None
    for split_file in ['train_processed.json', 'val_processed.json', 'test_processed.json']:
        file_path = data_path / split_file
        
        if not file_path.exists():
            continue
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Find meeting
        for m in data:
            if m.get('meeting_id') == meeting_id:
                meeting = m
                break
        
        if meeting:
            break
    
    if not meeting:
        print(f"❌ Meeting '{meeting_id}' not found!")
        print("\nAvailable meetings:")
        for split_file in ['train_processed.json', 'val_processed.json', 'test_processed.json']:
            file_path = data_path / split_file
            if file_path.exists():
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                print(f"\n{split_file}:")
                for m in data[:5]:  # Show first 5
                    print(f"  - {m.get('meeting_id')}")
        return
    
    print(f"\n📋 Meeting: {meeting_id}")
    print(f"📏 Transcript: {meeting['transcript_length']} words")
    print(f"👥 Utterances: {meeting['num_utterances']}")
    
    # Initialize summarizer
    print("\n🤖 Loading BART model...")
    summarizer = BaselineBARTSummarizer()
    
    # Generate summary
    print("✨ Generating summary...")
    generated = summarizer.summarize_meeting(meeting)
    
    # Show results
    print(f"\n{'='*80}")
    print("REFERENCE SUMMARY")
    print(f"{'='*80}")
    print(meeting.get('general_summary', 'N/A'))
    
    print(f"\n{'='*80}")
    print("GENERATED SUMMARY")
    print(f"{'='*80}")
    print(generated)
    
    print(f"\n{'='*80}")
    print("STATISTICS")
    print(f"{'='*80}")
    print(f"Transcript:  {meeting['transcript_length']} words")
    print(f"Reference:   {meeting['summary_length']} words")
    print(f"Generated:   {len(generated.split())} words")
    print(f"Compression: {meeting['transcript_length'] / len(generated.split()):.1f}x")


def interactive_mode():
    """
    Interactive summarization mode
    """
    print("\n" + "="*80)
    print("📝 Interactive Meeting Summarization")
    print("="*80)
    print("\nEnter your meeting transcript below.")
    print("Press Ctrl+D (Unix) or Ctrl+Z (Windows) when done.\n")
    
    # Read multiline input
    lines = []
    try:
        while True:
            line = input()
            lines.append(line)
    except EOFError:
        pass
    
    text = "\n".join(lines)
    
    if not text.strip():
        print("❌ No text entered!")
        return
    
    print(f"\n📏 Input length: {len(text.split())} words")
    
    # Initialize summarizer
    print("\n🤖 Loading BART model...")
    summarizer = BaselineBARTSummarizer()
    
    # Generate summary
    print("✨ Generating summary...")
    summary = summarizer.summarize(text)
    
    print(f"\n{'='*80}")
    print("SUMMARY")
    print(f"{'='*80}")
    print(summary)
    print(f"{'='*80}")
    print(f"📏 Summary length: {len(summary.split())} words")
    print(f"📊 Compression: {len(text.split()) / len(summary.split()):.1f}x")


def main():
    """
    Main CLI entry point
    """
    parser = argparse.ArgumentParser(
        description="Meeting Summarization CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Summarize a text file
  python summarize.py --file meeting.txt
  
  # Summarize and save output
  python summarize.py --file meeting.txt --output summary.txt
  
  # Summarize by meeting ID
  python summarize.py --meeting-id Bdb001
  
  # Interactive mode
  python summarize.py --interactive
        """
    )
    
    parser.add_argument(
        '--file', '-f',
        type=str,
        help='Path to input text file'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='Path to output summary file'
    )
    
    parser.add_argument(
        '--meeting-id', '-m',
        type=str,
        help='Meeting ID to summarize from processed data'
    )
    
    parser.add_argument(
        '--interactive', '-i',
        action='store_true',
        help='Interactive mode (paste text directly)'
    )
    
    args = parser.parse_args()
    
    # Execute based on arguments
    if args.file:
        summarize_file(args.file, args.output)
    elif args.meeting_id:
        summarize_meeting_id(args.meeting_id)
    elif args.interactive:
        interactive_mode()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
