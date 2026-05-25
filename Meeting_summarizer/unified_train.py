import json
import torch
from torch.utils.data import Dataset
from transformers import BartTokenizer, BartForConditionalGeneration, Trainer, TrainingArguments, EarlyStoppingCallback

# --- CONFIGURATION ---
MODEL_NAME = "facebook/bart-large-cnn"
TRAIN_PATH = 'data/unified/unified_train.jsonl'
VAL_PATH = 'data/unified/unified_val.jsonl'
OUTPUT_DIR = "./dasum_super_checkpoints"
FINAL_MODEL_DIR = "./final_dasum_super_model"

class UnifiedDataset(Dataset):
    def __init__(self, file_path, tokenizer, max_input_len=768, max_output_len=150):
        print(f"Loading data from {file_path} into memory...")
        self.data = []
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    self.data.append(json.loads(line))
        self.tokenizer = tokenizer
        self.max_input_len = max_input_len
        self.max_output_len = max_output_len
        print(f"Loaded {len(self.data)} samples.")

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        item = self.data[idx]
        
        # The instruction and context are already perfectly formatted from our unifier!
        input_text = f"{item['instruction']} {item['query']} context: {item['context']}"
        target_text = item['summary']
        
        inputs = self.tokenizer(input_text, max_length=self.max_input_len, truncation=True, padding="max_length", return_tensors="pt")
        labels = self.tokenizer(target_text, max_length=self.max_output_len, truncation=True, padding="max_length", return_tensors="pt")

        return {
            "input_ids": inputs["input_ids"].squeeze(),
            "attention_mask": inputs["attention_mask"].squeeze(),
            "labels": labels["input_ids"].squeeze()
        }

if __name__ == "__main__":
    print("=== INITIALIZING SUPER-MODEL TRAINING ===")
    
    # 1. Load Tokenizer and Base Model
    tokenizer = BartTokenizer.from_pretrained(MODEL_NAME)
    model = BartForConditionalGeneration.from_pretrained(MODEL_NAME)

    # 2. Advanced Training Arguments for Large Scale
    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        num_train_epochs=4,                 # 4 passes over 19k samples is plenty
        per_device_train_batch_size=1,      # Must stay 1 for RTX 3050 6GB
        gradient_accumulation_steps=16,     # Effective batch size of 16
        gradient_checkpointing=True,        # Saves VRAM
        fp16=True,                          # Speeds up math via Tensor Cores
        dataloader_num_workers=4,           # CPU feeds GPU faster
        
        # Checkpointing and Evaluation
        eval_strategy="steps",
        eval_steps=400,                     # Check loss every 400 steps
        save_strategy="steps",
        save_steps=400,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        
        # Optimization
        learning_rate=2e-5,
        weight_decay=0.01,
        warmup_ratio=0.05,                  # Gentle ramp-up for stability
        logging_steps=50,
        report_to="none",
        save_total_limit=2                  # Only keep the 2 best checkpoints to save disk space
    )

    # 3. Initialize Trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=UnifiedDataset(TRAIN_PATH, tokenizer),
        eval_dataset=UnifiedDataset(VAL_PATH, tokenizer),
        callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
    )

    # 4. Start Training
    print("\n[*] Starting the engine. This will take several hours. Grab a coffee.")
    trainer.train()
    
    # 5. Save Final Masterpiece
    print(f"\n[*] Training Complete! Saving best model to {FINAL_MODEL_DIR}")
    model.save_pretrained(FINAL_MODEL_DIR)
    tokenizer.save_pretrained(FINAL_MODEL_DIR)
    print("=== PIPELINE FINISHED ===") 