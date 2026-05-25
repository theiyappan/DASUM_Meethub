# Automated Meeting Summarization System - Implementation Plan

## Project: DASum - Dialogue-Act-Enhanced Extract-Abstract Framework

**Team Members:**
- Balaji Sekar – 2127230801014
- Devasena C A S – 2127230801019
- Iyappan N - 2127230801038

**Mentor:** Dr. P. Sharon Femi, ASP/INT

---

## Phase 1: Environment Setup & Dependencies (Week 1)

### 1.1 Python Environment Setup
```bash
# Create virtual environment
python -m venv meeting_env
source meeting_env/bin/activate  # Linux/Mac
# or
meeting_env\Scripts\activate  # Windows

# Install core dependencies
pip install torch transformers datasets
pip install nltk spacy rouge-score bert-score
pip install pandas numpy matplotlib seaborn
pip install scikit-learn jupyter notebook
pip install python-pptx python-docx
```

### 1.2 Download Required Models
```python
# Download NLTK data
import nltk
nltk.download('punkt')
nltk.download('stopwords')

# Download spaCy model
python -m spacy download en_core_web_sm
```

---

## Phase 2: Data Acquisition & Preprocessing (Week 1-2)

### 2.1 Download Datasets

**ICSI Meeting Corpus:**
- URL: https://groups.inf.ed.ac.uk/ami/icsi/
- Size: 70 hours, ~75 meetings
- Download transcripts and summaries

**QMSum Dataset:**
- URL: https://github.com/Yale-LILY/QMSum
- Size: 232 meetings, 1,808 query-summary pairs
- Clone repository and extract data

**AMI Corpus (Optional):**
- URL: https://groups.inf.ed.ac.uk/ami/corpus/
- Size: 140 meetings with action items

### 2.2 Data Preprocessing Pipeline

**Script:** `src/data_preprocessing.py`

Tasks:
1. Load raw meeting transcripts
2. Segment into utterances with speaker labels
3. Clean text (remove disfluencies, fix formatting)
4. Tokenize and normalize
5. Create train/validation/test splits (70/15/15)

---

## Phase 3: Dialogue Act Processing (Week 2-3)

### 3.1 Dialogue Act Annotation

**Categories:**
- Questions
- Answers
- Statements/Assertions
- Suggestions/Proposals
- Agreements/Disagreements
- Decisions
- Action Items
- Backchannels/Acknowledgments

### 3.2 Dialogue Act Prediction Model

**Approach 1:** Use pre-trained models
- Model: `bert-base-uncased` fine-tuned on dialogue act classification
- Dataset: Use AMI dialogue act annotations or SWBD-DAMSL

**Approach 2:** Train custom classifier
- Input: Utterance text + speaker + context
- Output: Dialogue act label
- Architecture: BERT + classification head

**Script:** `src/dialogue_act_predictor.py`

---

## Phase 4: Dialogue-Act-Guided Extraction (Week 3-4)

### 4.1 Extractive Summarization

**Method:** Sentence scoring based on:
1. Dialogue act importance weights
2. TF-IDF scores
3. Position in conversation
4. Speaker centrality
5. Similarity to other utterances

**Script:** `src/extractive_summarizer.py`

### 4.2 Key Utterance Selection

Priority order:
1. Decisions (highest weight)
2. Action items
3. Questions + Answers
4. Important statements
5. General discussion

**Output:** Top-k utterances forming extractive summary

---

## Phase 5: Transformer-Based Abstractive Summarization (Week 4-5)

### 5.1 Model Selection

**Primary Model:** BART (facebook/bart-large-cnn)
- Pre-trained on CNN/DailyMail
- Strong performance on abstractive summarization

**Alternative Models:**
- PEGASUS (google/pegasus-large)
- T5 (t5-base / t5-large)
- LED (allenai/led-large-16384) for long meetings

### 5.2 Fine-tuning Strategy

**Input:** Extracted utterances + dialogue act labels
**Output:** Abstractive summary

**Training Configuration:**
```python
from transformers import BartForConditionalGeneration, BartTokenizer

model = BartForConditionalGeneration.from_pretrained('facebook/bart-large-cnn')
tokenizer = BartTokenizer.from_pretrained('facebook/bart-large-cnn')

# Training parameters
learning_rate = 3e-5
batch_size = 4
epochs = 10
max_input_length = 1024
max_output_length = 256
```

**Script:** `src/abstractive_summarizer.py`

---

## Phase 6: Joint Multi-Task Learning (Week 5-6)

### 6.1 Multi-Task Architecture

**Shared Encoder:** BART encoder
**Task-Specific Heads:**
1. Summarization decoder (BART decoder)
2. Dialogue act classifier (classification head)

### 6.2 Loss Function

```
Total Loss = λ₁ * Summarization_Loss + λ₂ * DialogueAct_Loss
```

Where:
- λ₁ = 0.7 (summarization weight)
- λ₂ = 0.3 (dialogue act weight)

**Script:** `src/multitask_model.py`

---

## Phase 7: Evaluation & Optimization (Week 6-7)

### 7.1 Evaluation Metrics

**Automatic Metrics:**
1. **ROUGE (ROUGE-1, ROUGE-2, ROUGE-L)**
   ```python
   from rouge_score import rouge_scorer
   scorer = rouge_scorer.RougeScorer(['rouge1', 'rouge2', 'rougeL'])
   ```

2. **BERTScore**
   ```python
   from bert_score import score
   P, R, F1 = score(predictions, references, lang='en')
   ```

3. **BLEU Score** (optional)

**Task-Specific Metrics:**
- Action Item Recall
- Decision Detection F1
- Dialogue Act Accuracy

### 7.2 Baseline Comparisons

Compare against:
1. Lead-3 baseline (first 3 sentences)
2. TextRank extractive
3. BART without dialogue acts
4. Published results on ICSI/QMSum

**Script:** `src/evaluation.py`

---

## Phase 8: System Integration & Output Generation (Week 7-8)

### 8.1 Pipeline Integration

**End-to-End Pipeline:**
```
Meeting Transcript 
  → Dialogue Act Prediction 
  → Extractive Selection 
  → Abstractive Generation 
  → Structured Output
```

### 8.2 Structured Output Format

```json
{
  "meeting_id": "ICSI_001",
  "summary": "Main discussion focused on...",
  "decisions": [
    "Decided to proceed with approach A",
    "Agreed on timeline of 2 weeks"
  ],
  "action_items": [
    {
      "task": "Prepare dataset",
      "assignee": "John",
      "deadline": "Next meeting"
    }
  ],
  "key_discussion_points": [
    "Discussed pros and cons of method X",
    "Reviewed previous results"
  ]
}
```

**Script:** `src/pipeline.py`

---

## Implementation Scripts Overview

### Core Scripts to Implement:

1. **`src/config.py`** - Configuration and hyperparameters
2. **`src/data_loader.py`** - Load ICSI/QMSum datasets
3. **`src/data_preprocessing.py`** - Clean and prepare data
4. **`src/dialogue_act_predictor.py`** - Dialogue act classification
5. **`src/extractive_summarizer.py`** - Extractive summarization
6. **`src/abstractive_summarizer.py`** - BART-based abstraction
7. **`src/multitask_model.py`** - Joint training
8. **`src/evaluation.py`** - Metrics and evaluation
9. **`src/pipeline.py`** - Full end-to-end system
10. **`src/utils.py`** - Helper functions

### Jupyter Notebooks:

1. **`notebooks/01_data_exploration.ipynb`** - EDA
2. **`notebooks/02_dialogue_acts.ipynb`** - Dialogue act analysis
3. **`notebooks/03_extractive_experiments.ipynb`** - Extraction tests
4. **`notebooks/04_abstractive_experiments.ipynb`** - Abstraction tests
5. **`notebooks/05_results_analysis.ipynb`** - Results visualization

---

## Expected Deliverables

### 1. Code Repository
- All source code with documentation
- Requirements.txt
- README.md with setup instructions

### 2. Trained Models
- Fine-tuned BART model
- Dialogue act classifier
- Multi-task model

### 3. Results
- Performance metrics (ROUGE, BERTScore)
- Comparison with baselines
- Sample summaries

### 4. Documentation
- Project report (IEEE format)
- Presentation slides (already created)
- Demo video

### 5. Research Paper (Optional)
- Abstract, Introduction, Related Work
- Methodology, Experiments, Results
- Conclusion and Future Work

---

## Success Criteria

✅ ROUGE-1 > 0.40 on ICSI test set
✅ BERTScore F1 > 0.85
✅ Better than baseline extractive methods
✅ Structured output with decisions + action items
✅ Processing time < 30 seconds per meeting

---

## Next Steps - START HERE

### Immediate Actions (Today):

1. ✅ Set up Python environment
2. ✅ Install dependencies
3. ✅ Download ICSI or QMSum dataset
4. ✅ Run data exploration notebook
5. ✅ Implement basic data loader

### This Week:

- Complete data preprocessing
- Implement dialogue act predictor
- Start extractive summarization experiments

---

## Resources & References

### Datasets:
- ICSI: https://groups.inf.ed.ac.uk/ami/icsi/
- QMSum: https://github.com/Yale-LILY/QMSum
- AMI: https://groups.inf.ed.ac.uk/ami/corpus/

### Pre-trained Models:
- BART: https://huggingface.co/facebook/bart-large-cnn
- PEGASUS: https://huggingface.co/google/pegasus-large
- BERT: https://huggingface.co/bert-base-uncased

### Documentation:
- Transformers: https://huggingface.co/docs/transformers/
- PyTorch: https://pytorch.org/docs/
- ROUGE: https://github.com/google-research/google-research/tree/master/rouge

---

**STATUS:** Ready to begin implementation!
**START DATE:** [Current Date]
**TARGET COMPLETION:** 8 weeks from start
