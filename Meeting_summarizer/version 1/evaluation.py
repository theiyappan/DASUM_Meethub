"""
Evaluation Metrics for Meeting Summarization
Calculates ROUGE and BERTScore
"""

import json
from pathlib import Path
from typing import List, Dict, Tuple
import numpy as np
from rouge_score import rouge_scorer
from bert_score import score as bert_score
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SummarizationEvaluator:
    """
    Evaluate summarization using ROUGE and BERTScore
    """
    
    def __init__(self):
        """Initialize evaluator with ROUGE scorer"""
        self.rouge_scorer = rouge_scorer.RougeScorer(
            ['rouge1', 'rouge2', 'rougeL'],
            use_stemmer=True
        )
    
    def calculate_rouge(
        self, 
        predictions: List[str], 
        references: List[str]
    ) -> Dict[str, float]:
        """
        Calculate ROUGE scores
        
        Args:
            predictions: List of generated summaries
            references: List of reference summaries
            
        Returns:
            Dictionary with average ROUGE scores
        """
        rouge_scores = {
            'rouge1_f': [],
            'rouge1_p': [],
            'rouge1_r': [],
            'rouge2_f': [],
            'rouge2_p': [],
            'rouge2_r': [],
            'rougeL_f': [],
            'rougeL_p': [],
            'rougeL_r': []
        }
        
        for pred, ref in zip(predictions, references):
            scores = self.rouge_scorer.score(ref, pred)
            
            for metric in ['rouge1', 'rouge2', 'rougeL']:
                rouge_scores[f'{metric}_f'].append(scores[metric].fmeasure)
                rouge_scores[f'{metric}_p'].append(scores[metric].precision)
                rouge_scores[f'{metric}_r'].append(scores[metric].recall)
        
        # Calculate averages
        avg_scores = {
            key: np.mean(values) for key, values in rouge_scores.items()
        }
        
        return avg_scores
    
    def calculate_bertscore(
        self,
        predictions: List[str],
        references: List[str],
        lang: str = 'en',
        batch_size: int = 8
    ) -> Dict[str, float]:
        """
        Calculate BERTScore
        
        Args:
            predictions: List of generated summaries
            references: List of reference summaries
            lang: Language code
            batch_size: Batch size for processing
            
        Returns:
            Dictionary with average BERTScore metrics
        """
        logger.info("Calculating BERTScore (this may take a while)...")
        
        P, R, F1 = bert_score(
            predictions,
            references,
            lang=lang,
            batch_size=batch_size,
            verbose=False
        )
        
        return {
            'bertscore_precision': P.mean().item(),
            'bertscore_recall': R.mean().item(),
            'bertscore_f1': F1.mean().item()
        }
    
    def evaluate(
        self,
        predictions: List[str],
        references: List[str],
        use_bertscore: bool = True
    ) -> Dict[str, float]:
        """
        Complete evaluation with all metrics
        
        Args:
            predictions: List of generated summaries
            references: List of reference summaries
            use_bertscore: Whether to calculate BERTScore
            
        Returns:
            Dictionary with all metrics
        """
        logger.info(f"\n{'='*80}")
        logger.info("Starting Evaluation")
        logger.info(f"{'='*80}")
        logger.info(f"Number of examples: {len(predictions)}")
        
        # ROUGE scores
        logger.info("\nCalculating ROUGE scores...")
        rouge_scores = self.calculate_rouge(predictions, references)
        
        # BERTScore (optional, slower)
        all_scores = rouge_scores.copy()
        
        if use_bertscore:
            bert_scores = self.calculate_bertscore(predictions, references)
            all_scores.update(bert_scores)
        
        return all_scores
    
    def print_scores(self, scores: Dict[str, float]):
        """
        Print scores in a formatted table
        
        Args:
            scores: Dictionary of metric scores
        """
        print("\n" + "="*80)
        print("EVALUATION RESULTS")
        print("="*80)
        
        print("\n📊 ROUGE Scores:")
        print(f"  ROUGE-1:")
        print(f"    - F1:        {scores.get('rouge1_f', 0):.4f}")
        print(f"    - Precision: {scores.get('rouge1_p', 0):.4f}")
        print(f"    - Recall:    {scores.get('rouge1_r', 0):.4f}")
        
        print(f"\n  ROUGE-2:")
        print(f"    - F1:        {scores.get('rouge2_f', 0):.4f}")
        print(f"    - Precision: {scores.get('rouge2_p', 0):.4f}")
        print(f"    - Recall:    {scores.get('rouge2_r', 0):.4f}")
        
        print(f"\n  ROUGE-L:")
        print(f"    - F1:        {scores.get('rougeL_f', 0):.4f}")
        print(f"    - Precision: {scores.get('rougeL_p', 0):.4f}")
        print(f"    - Recall:    {scores.get('rougeL_r', 0):.4f}")
        
        if 'bertscore_f1' in scores:
            print("\n📊 BERTScore:")
            print(f"    - F1:        {scores['bertscore_f1']:.4f}")
            print(f"    - Precision: {scores['bertscore_precision']:.4f}")
            print(f"    - Recall:    {scores['bertscore_recall']:.4f}")
        
        print("\n" + "="*80)
    
    def save_results(self, scores: Dict[str, float], output_path: Path):
        """
        Save evaluation results to JSON
        
        Args:
            scores: Dictionary of scores
            output_path: Output file path
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(scores, f, indent=2)
        
        logger.info(f"✅ Results saved to: {output_path}")


def evaluate_baseline():
    """
    Evaluate baseline BART on validation set
    """
    from baseline_summarizer import BaselineBARTSummarizer
    
    logger.info("\n" + "="*80)
    logger.info("Baseline Model Evaluation")
    logger.info("="*80)
    
    # Load validation data
    data_path = Path("data/processed/val_processed.json")
    
    if not data_path.exists():
        logger.error(f"❌ File not found: {data_path}")
        return
    
    with open(data_path, 'r', encoding='utf-8') as f:
        val_data = json.load(f)
    
    logger.info(f"\n✅ Loaded {len(val_data)} validation meetings")
    
    # Initialize models
    logger.info("\nInitializing summarizer...")
    summarizer = BaselineBARTSummarizer()
    
    logger.info("Initializing evaluator...")
    evaluator = SummarizationEvaluator()
    
    # Generate summaries
    logger.info("\n🤖 Generating summaries for all validation meetings...")
    
    predictions = []
    references = []
    
    # Use smaller subset for testing (remove [:5] for full evaluation)
    for meeting in val_data[:5]:  # Remove [:5] for full evaluation
        # Generate summary
        generated = summarizer.summarize_meeting(meeting)
        reference = meeting.get('general_summary', '')
        
        predictions.append(generated)
        references.append(reference)
    
    logger.info(f"✅ Generated {len(predictions)} summaries")
    
    # Evaluate
    scores = evaluator.evaluate(
        predictions, 
        references,
        use_bertscore=False  # Set to True for BERTScore (slower)
    )
    
    # Print results
    evaluator.print_scores(scores)
    
    # Save results
    output_path = Path("results/baseline_evaluation.json")
    evaluator.save_results(scores, output_path)
    
    logger.info("\n✅ Evaluation complete!")


if __name__ == "__main__":
    evaluate_baseline()
