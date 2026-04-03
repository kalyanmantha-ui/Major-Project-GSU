"""
Data Preprocessing Script

This script handles:
- Loading raw datasets (CSV files)
- Tokenizing code snippets and review comments
- Encoding labels (intent and severity)
- Splitting into train/validation/test sets
- Saving preprocessed data
"""

import pandas as pd
import numpy as np
from transformers import AutoTokenizer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import os
import torch
import config

# Configuration (imported from config.py)
MODEL_NAME = config.MODEL_NAME
DATA_DIR = config.DATA_DIR
PREPROCESSED_DIR = config.PREPROCESSED_DIR
MAX_LENGTH = config.MAX_LENGTH

# Intent categories (adjust based on your dataset)
INTENT_CATEGORIES = [
    "Readability Improvement",
    "Bug Fix",
    "Optimization",
    "Security Issue",
    "Code Style"
]

# Severity levels
SEVERITY_LEVELS = ["Critical", "Moderate", "Minor"]

def load_and_clean_data(csv_path):
    """Load CSV data and perform basic cleaning"""
    print(f"📖 Loading data from {csv_path}...")
    df = pd.read_csv(csv_path)
    
    # Basic cleaning
    # Remove rows with missing values
    df = df.dropna(subset=['code_snippet', 'review_comment'])
    
    # Remove very long comments (optional)
    df = df[df['review_comment'].str.len() < 1000]
    
    # Remove duplicates
    df = df.drop_duplicates(subset=['code_snippet', 'review_comment'])
    
    print(f"✅ Loaded {len(df)} samples")
    return df

def tokenize_data(df, tokenizer):
    """Tokenize code snippets and review comments"""
    print("🔤 Tokenizing data...")
    
    # Combine code and comment for input
    texts = df['code_snippet'].astype(str) + " [SEP] " + df['review_comment'].astype(str)
    
    # Tokenize (return as lists, not tensors, for dataset class)
    encodings = tokenizer(
        texts.tolist(),
        truncation=True,
        padding=True,
        max_length=MAX_LENGTH,
        return_tensors=None  # Return as lists for dataset class
    )
    
    print(f"✅ Tokenized {len(texts)} samples")
    return encodings

def encode_labels(df, label_column, label_encoder=None):
    """Encode categorical labels to integers"""
    if label_encoder is None:
        label_encoder = LabelEncoder()
        labels = label_encoder.fit_transform(df[label_column])
        return labels, label_encoder
    else:
        labels = label_encoder.transform(df[label_column])
        return labels, label_encoder

def preprocess_dataset():
    """Main preprocessing pipeline"""
    print("=" * 50)
    print("🔄 Starting Data Preprocessing")
    print("=" * 50)
    
    # Create directories
    os.makedirs(PREPROCESSED_DIR, exist_ok=True)
    os.makedirs(DATA_DIR, exist_ok=True)
    
    # Load tokenizer
    print("\n📦 Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    
    # Check if data files exist
    train_path = os.path.join(DATA_DIR, "train.csv")
    val_path = os.path.join(DATA_DIR, "val.csv")
    test_path = os.path.join(DATA_DIR, "test.csv")
    
    if not os.path.exists(train_path):
        print(f"⚠️  {train_path} not found!")
        print("Please create your dataset files first (UPDATE 2)")
        return
    
    # Load datasets
    train_df = load_and_clean_data(train_path)
    
    if os.path.exists(val_path):
        val_df = load_and_clean_data(val_path)
    else:
        # Split train into train/val if val doesn't exist
        val_size = config.VAL_SPLIT / (config.VAL_SPLIT + (1 - config.TRAIN_SPLIT))
        train_df, val_df = train_test_split(train_df, test_size=val_size, random_state=42)
    
    if os.path.exists(test_path):
        test_df = load_and_clean_data(test_path)
    else:
        # Split train further if test doesn't exist
        test_size = (1 - config.TRAIN_SPLIT - config.VAL_SPLIT) / (1 - config.VAL_SPLIT)
        train_df, test_df = train_test_split(train_df, test_size=test_size, random_state=42)
    
    # Tokenize
    train_encodings = tokenize_data(train_df, tokenizer)
    val_encodings = tokenize_data(val_df, tokenizer)
    test_encodings = tokenize_data(test_df, tokenizer)
    
    # Encode labels (severity)
    if 'severity' in train_df.columns:
        train_labels, severity_encoder = encode_labels(train_df, 'severity')
        val_labels, _ = encode_labels(val_df, 'severity', severity_encoder)
        test_labels, _ = encode_labels(test_df, 'severity', severity_encoder)
    else:
        print("⚠️  'severity' column not found. Creating dummy labels.")
        train_labels = np.zeros(len(train_df))
        val_labels = np.zeros(len(val_df))
        test_labels = np.zeros(len(test_df))
    
    # Save preprocessed data
    print("\n💾 Saving preprocessed data...")
    import pickle
    
    preprocessed_data = {
        'train_encodings': train_encodings,
        'train_labels': train_labels,
        'val_encodings': val_encodings,
        'val_labels': val_labels,
        'test_encodings': test_encodings,
        'test_labels': test_labels,
    }
    
    # Save as pickle for easier loading
    with open(os.path.join(PREPROCESSED_DIR, "preprocessed_data.pkl"), 'wb') as f:
        pickle.dump(preprocessed_data, f)
    
    # Also save as torch for backward compatibility
    torch.save({
        'train_encodings': train_encodings,
        'train_labels': torch.tensor(train_labels),
        'val_encodings': val_encodings,
        'val_labels': torch.tensor(val_labels),
        'test_encodings': test_encodings,
        'test_labels': torch.tensor(test_labels),
    }, os.path.join(PREPROCESSED_DIR, "preprocessed_data.pt"))
    
    print(f"✅ Preprocessing complete! Data saved to {PREPROCESSED_DIR}")
    print(f"   Train samples: {len(train_df)}")
    print(f"   Val samples: {len(val_df)}")
    print(f"   Test samples: {len(test_df)}")

if __name__ == "__main__":
    preprocess_dataset()

