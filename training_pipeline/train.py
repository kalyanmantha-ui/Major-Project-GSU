"""
AI-Powered Code Review System - Main Training Script

This script handles:
- Loading preprocessed datasets
- Model initialization (CodeBERT)
- Baseline model testing (UPDATE 4)
- Full fine-tuning (UPDATE 5)
- Evaluation and metrics
- Model saving
"""

import os
import torch
import pickle
import numpy as np
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    Trainer,
    TrainingArguments
)
from sklearn.metrics import accuracy_score, f1_score, classification_report
from dataset import CodeReviewDataset
import config

# Configuration (imported from config.py)
MODEL_NAME = config.MODEL_NAME
NUM_LABELS_SEVERITY = config.NUM_LABELS_SEVERITY
OUTPUT_DIR = config.OUTPUT_DIR
MODEL_SAVE_DIR = config.MODEL_SAVE_DIR
PREPROCESSED_DIR = config.PREPROCESSED_DIR

def compute_metrics(eval_pred):
    """Compute accuracy and F1 score for evaluation"""
    predictions, labels = eval_pred
    predictions = np.argmax(predictions, axis=1)
    accuracy = accuracy_score(labels, predictions)
    f1 = f1_score(labels, predictions, average='weighted')
    return {
        'accuracy': accuracy,
        'f1': f1
    }

def load_preprocessed_data():
    """Load preprocessed data from pickle file"""
    preprocessed_path = os.path.join(PREPROCESSED_DIR, "preprocessed_data.pkl")
    
    if not os.path.exists(preprocessed_path):
        raise FileNotFoundError(
            f"Preprocessed data not found at {preprocessed_path}. "
            "Please run preprocess.py first."
        )
    
    with open(preprocessed_path, 'rb') as f:
        data = pickle.load(f)
    
    return data

def create_baseline_model(tokenizer):
    """UPDATE 4: Create and test baseline model"""
    print("\n" + "=" * 50)
    print("📊 UPDATE 4: Baseline Model")
    print("=" * 50)
    
    # Load model
    print(f"\n📦 Loading {MODEL_NAME}...")
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME,
        num_labels=NUM_LABELS_SEVERITY
    )
    
    print("✅ Baseline model loaded successfully!")
    print(f"   Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    print(f"   Trainable parameters: {sum(p.numel() for p in model.parameters() if p.requires_grad):,}")
    
    return model

def fine_tune_model(model, train_dataset, val_dataset, tokenizer):
    """UPDATE 5: Fine-tune the model"""
    print("\n" + "=" * 50)
    print("🔧 UPDATE 5: Fine-Tuning Phase")
    print("=" * 50)
    
    # Training arguments (from config)
    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        num_train_epochs=config.NUM_TRAIN_EPOCHS,
        per_device_train_batch_size=config.PER_DEVICE_TRAIN_BATCH_SIZE,
        per_device_eval_batch_size=config.PER_DEVICE_EVAL_BATCH_SIZE,
        warmup_steps=config.WARMUP_STEPS,
        weight_decay=config.WEIGHT_DECAY,
        learning_rate=config.LEARNING_RATE,
        logging_dir=os.path.join(OUTPUT_DIR, "logs"),
        logging_steps=config.LOGGING_STEPS,
        eval_strategy=config.EVAL_STRATEGY,
        save_strategy=config.SAVE_STRATEGY,
        load_best_model_at_end=True,
        save_total_limit=config.SAVE_TOTAL_LIMIT,
        report_to="none",  # Disable wandb/tensorboard
    )
    
    # Create trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        compute_metrics=compute_metrics,
    )
    
    # Train
    print("\n🚀 Starting training...")
    train_result = trainer.train()
    
    # Save model
    print(f"\n💾 Saving fine-tuned model to {MODEL_SAVE_DIR}...")
    os.makedirs(MODEL_SAVE_DIR, exist_ok=True)
    trainer.save_model(MODEL_SAVE_DIR)
    tokenizer.save_pretrained(MODEL_SAVE_DIR)
    
    # Evaluation
    print("\n📊 Evaluating on validation set...")
    eval_results = trainer.evaluate()
    
    print("\n" + "=" * 50)
    print("📈 Training Results")
    print("=" * 50)
    print(f"Training Loss: {train_result.training_loss:.4f}")
    print(f"Validation Accuracy: {eval_results['eval_accuracy']:.4f}")
    print(f"Validation F1 Score: {eval_results['eval_f1']:.4f}")
    
    return trainer, eval_results

def main():
    print("=" * 50)
    print("🚀 AI-Powered Code Review System")
    print("=" * 50)
    
    # Check device
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"\n💻 Using device: {device}")
    
    # Load tokenizer
    print("\n📦 Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    # Load preprocessed data
    print("\n📚 Loading preprocessed data...")
    data = load_preprocessed_data()
    
    # Create datasets
    print("\n📝 Creating PyTorch datasets...")
    train_dataset = CodeReviewDataset(data['train_encodings'], data['train_labels'])
    val_dataset = CodeReviewDataset(data['val_encodings'], data['val_labels'])
    test_dataset = CodeReviewDataset(data['test_encodings'], data['test_labels'])
    
    print(f"   Train samples: {len(train_dataset)}")
    print(f"   Val samples: {len(val_dataset)}")
    print(f"   Test samples: {len(test_dataset)}")
    
    # UPDATE 4: Baseline Model
    model = create_baseline_model(tokenizer)
    
    # Quick baseline test (optional - test on a few samples)
    print("\n🧪 Running baseline test on a few samples...")
    model.eval()
    with torch.no_grad():
        sample = train_dataset[0]
        inputs = {k: v.unsqueeze(0) for k, v in sample.items() if k != 'labels'}
        outputs = model(**inputs)
        print(f"   Sample prediction shape: {outputs.logits.shape}")
        print(f"   Sample prediction: {torch.softmax(outputs.logits, dim=-1)}")
    
    # UPDATE 5: Fine-tuning
    trainer, eval_results = fine_tune_model(model, train_dataset, val_dataset, tokenizer)
    
    # Final evaluation on test set
    print("\n" + "=" * 50)
    print("🎯 Final Test Set Evaluation")
    print("=" * 50)
    test_results = trainer.evaluate(test_dataset)
    print(f"Test Accuracy: {test_results['eval_accuracy']:.4f}")
    print(f"Test F1 Score: {test_results['eval_f1']:.4f}")
    
    print("\n✅ Training complete!")
    print(f"   Model saved to: {MODEL_SAVE_DIR}")
    print(f"   Results saved to: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
