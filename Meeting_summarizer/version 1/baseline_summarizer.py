"""
Baseline BART Summarization Model
Uses pre-trained BART without dialogue acts
"""

import json
import torch
from pathlib import Path
from typing import List, Dict
from transformers import BartTokenizer, BartForConditionalGeneration
from tqdm import tqdm
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaselineBARTSummarizer:
    """
    Baseline summarizer using pre-trained BART
    """
    
    def __init__(self, model_name: str = "facebook/bart-large-cnn", device: str = None):
        """
        Initialize BART model and tokenizer
        
        Args:
            model_name: Pre-trained model name
            device: Device to use (cuda/cpu)
        """
        logger.info(f"Loading {model_name}...")
        
        # Set device
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
        
        logger.info(f"Using device: {self.device}")
        
        # Load tokenizer and model
        self.tokenizer = BartTokenizer.from_pretrained(model_name)
        self.model = BartForConditionalGeneration.from_pretrained(model_name)
        self.model.to(self.device)
        self.model.eval()
        
        logger.info("✅ Model loaded successfully!")
    
    def summarize(
        self, 
        text: str, 
        max_length: int = 256,
        min_length: int = 50,
        num_beams: int = 4,
        length_penalty: float = 2.0,
        early_stopping: bool = True
    ) -> str:
        """
        Generate summary for input text
        
        Args:
            text: Input meeting transcript
            max_length: Maximum summary length
            min_length: Minimum summary length
            num_beams: Beam search size
            length_penalty: Length penalty for generation
            early_stopping: Whether to stop early
            
        Returns:
            Generated summary
        """
        # Tokenize input
        inputs = self.tokenizer(
            text,
            max_length=1024,  # BART max input
            truncation=True,
            padding="max_length",
            return_tensors="pt"
        )
        
        # Move to device
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        # Generate summary
        with torch.no_grad():
            summary_ids = self.model.generate(
                inputs["input_ids"],
                attention_mask=inputs["attention_mask"],
                max_length=max_length,
                min_length=min_length,
                num_beams=num_beams,
                length_penalty=length_penalty,
                early_stopping=early_stopping,
                no_repeat_ngram_size=3  # Avoid repetition
            )
        
        # Decode summary
        summary = self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)
        
        return summary
    
    def summarize_batch(
        self,
        texts: List[str],
        batch_size: int = 4,
        **kwargs
    ) -> List[str]:
        """
        Generate summaries for multiple texts
        
        Args:
            texts: List of input texts
            batch_size: Batch size for processing
            **kwargs: Arguments for summarize()
            
        Returns:
            List of generated summaries
        """
        summaries = []
        
        for i in tqdm(range(0, len(texts), batch_size), desc="Summarizing"):
            batch = texts[i:i + batch_size]
            
            for text in batch:
                summary = self.summarize(text, **kwargs)
                summaries.append(summary)
        
        return summaries
    
    def summarize_meeting(self, meeting: Dict, **kwargs) -> str:
        """
        Summarize a preprocessed meeting
        
        Args:
            meeting: Preprocessed meeting dict
            **kwargs: Arguments for summarize()
            
        Returns:
            Generated summary
        """
        transcript = meeting.get('transcript', '')
        return self.summarize(transcript, **kwargs)


def test_baseline():
    """
    Test baseline summarizer on sample data
    """
    logger.info("\n" + "="*80)
    logger.info("Testing Baseline BART Summarizer")
    logger.info("="*80)
    
    # Load sample processed data
    data_path = Path("data/processed/val_processed.json")
    
    if not data_path.exists():
        logger.error(f"❌ File not found: {data_path}")
        logger.error("Please run data preprocessing first!")
        return
    
    # Load data
    with open(data_path, 'r', encoding='utf-8') as f:
        val_data = json.load(f)
    
    logger.info(f"\n✅ Loaded {len(val_data)} validation meetings")
    
    # Initialize summarizer
    summarizer = BaselineBARTSummarizer()
    
    # Test on first 3 meetings
    num_samples = min(3, len(val_data))
    
    logger.info(f"\n📝 Testing on {num_samples} sample meetings...\n")
    
    for i in range(num_samples):
        meeting = val_data[i]
        
        logger.info(f"\n{'='*80}")
        logger.info(f"Meeting {i+1}: {meeting['meeting_id']}")
        logger.info(f"{'='*80}")
        
        # Original summary
        reference_summary = meeting.get('general_summary', '')
        logger.info(f"\n📄 Reference Summary ({len(reference_summary.split())} words):")
        logger.info(f"{reference_summary}\n")
        
        # Generate summary
        logger.info("🤖 Generating summary...")
        generated_summary = summarizer.summarize_meeting(meeting)
        
        logger.info(f"\n🤖 Generated Summary ({len(generated_summary.split())} words):")
        logger.info(f"{generated_summary}\n")
        
        logger.info(f"📊 Stats:")
        logger.info(f"  - Transcript: {meeting['transcript_length']} words")
        logger.info(f"  - Reference: {len(reference_summary.split())} words")
        logger.info(f"  - Generated: {len(generated_summary.split())} words")
        logger.info(f"  - Compression: {meeting['transcript_length'] / len(generated_summary.split()):.1f}x")
    
    logger.info("\n" + "="*80)
    logger.info("✅ Baseline test complete!")
    logger.info("="*80)


if __name__ == "__main__":
    test_baseline()
