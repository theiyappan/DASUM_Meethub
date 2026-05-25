"""
Configuration file for Meeting Summarization System
"""

import os
from pathlib import Path

# ============================================================================
# PROJECT PATHS
# ============================================================================

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = PROJECT_ROOT / "models"
RESULTS_DIR = PROJECT_ROOT / "results"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"

# Create directories if they don't exist
for dir_path in [DATA_DIR, MODELS_DIR, RESULTS_DIR, OUTPUTS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# ============================================================================
# DATASET CONFIGURATION
# ============================================================================

DATASETS = {
    "icsi": {
        "name": "ICSI Meeting Corpus",
        "path": DATA_DIR / "icsi",
        "url": "https://groups.inf.ed.ac.uk/ami/icsi/",
        "size": "70 hours, ~75 meetings"
    },
    "qmsum": {
        "name": "QMSum",
        "path": DATA_DIR / "qmsum",
        "url": "https://github.com/Yale-LILY/QMSum",
        "size": "232 meetings, 1,808 query-summary pairs"
    },
    "ami": {
        "name": "AMI Meeting Corpus",
        "path": DATA_DIR / "ami",
        "url": "https://groups.inf.ed.ac.uk/ami/corpus/",
        "size": "140 meetings"
    }
}

# Data split ratios
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15

# ============================================================================
# MODEL CONFIGURATION
# ============================================================================

# Pre-trained models
PRETRAINED_MODELS = {
    "bart": "facebook/bart-large-cnn",
    "pegasus": "google/pegasus-large",
    "t5": "t5-base",
    "bert": "bert-base-uncased",
    "led": "allenai/led-large-16384"
}

# Model selection for different tasks
SUMMARIZATION_MODEL = "bart"  # Options: bart, pegasus, t5, led
DIALOGUE_ACT_MODEL = "bert"   # Options: bert, roberta, distilbert

# ============================================================================
# DIALOGUE ACT CATEGORIES
# ============================================================================

DIALOGUE_ACTS = [
    "Question",
    "Answer",
    "Statement",
    "Suggestion",
    "Agreement",
    "Disagreement",
    "Decision",
    "Action_Item",
    "Backchannel",
    "Other"
]

# Dialogue act importance weights for extraction
DIALOGUE_ACT_WEIGHTS = {
    "Decision": 1.0,
    "Action_Item": 0.95,
    "Question": 0.75,
    "Answer": 0.75,
    "Suggestion": 0.70,
    "Agreement": 0.60,
    "Statement": 0.50,
    "Disagreement": 0.55,
    "Backchannel": 0.10,
    "Other": 0.30
}

# ============================================================================
# TRAINING HYPERPARAMETERS
# ============================================================================

# General training parameters
RANDOM_SEED = 42
DEVICE = "cuda" if os.environ.get("CUDA_VISIBLE_DEVICES") else "cpu"

# Summarization model training
SUMMARIZATION_CONFIG = {
    "learning_rate": 3e-5,
    "batch_size": 4,
    "num_epochs": 10,
    "max_input_length": 1024,
    "max_output_length": 256,
    "gradient_accumulation_steps": 4,
    "warmup_steps": 500,
    "weight_decay": 0.01,
    "adam_epsilon": 1e-8,
    "max_grad_norm": 1.0
}

# Dialogue act classifier training
DIALOGUE_ACT_CONFIG = {
    "learning_rate": 2e-5,
    "batch_size": 16,
    "num_epochs": 5,
    "max_seq_length": 128,
    "dropout_rate": 0.1
}

# Multi-task learning
MULTITASK_CONFIG = {
    "summarization_weight": 0.7,  # λ₁
    "dialogue_act_weight": 0.3,   # λ₂
    "learning_rate": 3e-5,
    "batch_size": 4,
    "num_epochs": 15
}

# ============================================================================
# EXTRACTION PARAMETERS
# ============================================================================

EXTRACTION_CONFIG = {
    "top_k_sentences": 15,  # Number of sentences to extract
    "min_sentence_length": 5,  # Minimum words per sentence
    "max_sentence_length": 50,  # Maximum words per sentence
    "similarity_threshold": 0.7,  # For redundancy removal
    "position_weight": 0.2,  # Weight for sentence position
    "tfidf_weight": 0.3,  # Weight for TF-IDF score
    "dialogue_act_weight": 0.5  # Weight for dialogue act importance
}

# ============================================================================
# EVALUATION CONFIGURATION
# ============================================================================

EVALUATION_METRICS = [
    "rouge1",
    "rouge2",
    "rougeL",
    "bertscore",
    "bleu"
]

# ROUGE configuration
ROUGE_CONFIG = {
    "use_stemmer": True,
    "split_summaries": True
}

# BERTScore configuration
BERTSCORE_CONFIG = {
    "lang": "en",
    "rescale_with_baseline": True,
    "idf": True
}

# ============================================================================
# OUTPUT CONFIGURATION
# ============================================================================

OUTPUT_FORMAT = {
    "include_summary": True,
    "include_decisions": True,
    "include_action_items": True,
    "include_discussion_points": True,
    "include_metadata": True
}

# Summary length constraints
MIN_SUMMARY_LENGTH = 50  # words
MAX_SUMMARY_LENGTH = 300  # words
TARGET_SUMMARY_RATIO = 0.15  # 15% of original length

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

LOGGING_CONFIG = {
    "level": "INFO",  # DEBUG, INFO, WARNING, ERROR
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "log_file": PROJECT_ROOT / "logs" / "training.log"
}

# Create logs directory
(PROJECT_ROOT / "logs").mkdir(parents=True, exist_ok=True)

# ============================================================================
# EXPERIMENT TRACKING
# ============================================================================

EXPERIMENT_NAME = "DASum_v1"
WANDB_PROJECT = "meeting-summarization"  # For Weights & Biases tracking (optional)
SAVE_CHECKPOINTS = True
CHECKPOINT_FREQUENCY = 1000  # Save every N steps

# ============================================================================
# INFERENCE CONFIGURATION
# ============================================================================

INFERENCE_CONFIG = {
    "beam_size": 4,
    "no_repeat_ngram_size": 3,
    "length_penalty": 2.0,
    "min_length": 50,
    "max_length": 300,
    "early_stopping": True
}

# ============================================================================
# PREPROCESSING CONFIGURATION
# ============================================================================

PREPROCESSING_CONFIG = {
    "lowercase": False,
    "remove_punctuation": False,
    "remove_stopwords": False,
    "remove_disfluencies": True,  # Remove "um", "uh", etc.
    "normalize_speakers": True,
    "segment_by_speaker": True
}

# Disfluency patterns to remove
DISFLUENCIES = [
    "um", "uh", "er", "ah", "like", "you know", "sort of",
    "kind of", "i mean", "well", "so", "okay", "right"
]

# ============================================================================
# PERFORMANCE THRESHOLDS
# ============================================================================

SUCCESS_CRITERIA = {
    "rouge1": 0.40,
    "rouge2": 0.18,
    "rougeL": 0.35,
    "bertscore_f1": 0.85,
    "processing_time": 30.0  # seconds per meeting
}

# ============================================================================
# DEBUGGING & DEVELOPMENT
# ============================================================================

DEBUG_MODE = False
VERBOSE = True
SAVE_INTERMEDIATE_RESULTS = True
NUM_SAMPLES_DEBUG = 10  # Number of samples to use in debug mode

# ============================================================================
# API CONFIGURATION (Optional)
# ============================================================================

API_CONFIG = {
    "host": "0.0.0.0",
    "port": 8000,
    "enable_cors": True,
    "max_upload_size": 10 * 1024 * 1024,  # 10 MB
}

print(f"✅ Configuration loaded successfully!")
print(f"📁 Project root: {PROJECT_ROOT}")
print(f"🤖 Summarization model: {PRETRAINED_MODELS[SUMMARIZATION_MODEL]}")
print(f"💾 Data directory: {DATA_DIR}")
