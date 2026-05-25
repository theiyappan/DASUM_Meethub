from rouge_score import rouge_scorer

def calculate_rouge_scores(reference_summary, generated_summary):
    """
    Calculates ROUGE-1, ROUGE-2, and ROUGE-L scores for a generated summary.
    """
    # Initialize the scorer. 
    # use_stemmer=True removes word suffixes (e.g., "running" -> "run") for fairer matching
    scorer = rouge_scorer.RougeScorer(['rouge1', 'rouge2', 'rougeL'], use_stemmer=True)
    
    # Calculate the scores
    scores = scorer.score(reference_summary, generated_summary)
    
    return scores

def print_scores(scores):
    """ Helper function to print scores in a clean, readable format """
    for metric, score in scores.items():
        print(f"--- {metric.upper()} ---")
        print(f"Precision: {score.precision:.4f} (How much of the generated text was relevant?)")
        print(f"Recall:    {score.recall:.4f} (How much of the human text did the AI capture?)")
        print(f"F1-Score:  {score.fmeasure:.4f} (The harmonic mean / overall score)")
        print("-" * 30)

# ==========================================
# TEST DATA (Meeting Summarization Context)
# ==========================================

# 1. The "Gold Standard" Human Summary (What the AI *should* have generated)
human_reference = (
    "The team decided to migrate the backend database to MySQL by next Friday. "
    "John will handle the schema design, and Sarah will update the API endpoints. "
    "The frontend deployment is delayed until the following Monday."
)

# 2. The AI-Generated Summary (What your BART model actually output)
ai_generated = (
    "The backend database will be migrated to MySQL by next Friday. "
    "John is responsible for schema design. Sarah will handle the API endpoints. "
    "Frontend deployment is pushed back to Monday."
)

if __name__ == "__main__":
    print("Evaluating DASum AI Model Performance...\n")
    
    # Run the evaluation
    evaluation_scores = calculate_rouge_scores(human_reference, ai_generated)
    
    # Print the results
    print_scores(evaluation_scores)