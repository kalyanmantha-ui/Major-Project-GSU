"""
Inference Script

Use this script to make predictions on new code snippets
using the fine-tuned model.
"""

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import os
import config

MODEL_SAVE_DIR = config.MODEL_SAVE_DIR
MODEL_NAME = config.MODEL_NAME
SEVERITY_LABELS = config.SEVERITY_LABELS

def load_model():
    """Load the fine-tuned model and tokenizer"""
    if not os.path.exists(MODEL_SAVE_DIR):
        print(f"⚠️  Model not found at {MODEL_SAVE_DIR}")
        print("   Please train the model first using train.py")
        return None, None
    
    print(f"📦 Loading model from {MODEL_SAVE_DIR}...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_SAVE_DIR)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_SAVE_DIR)
    model.eval()
    
    return model, tokenizer

def predict_severity(code_snippet, review_comment, model, tokenizer):
    """Predict severity for a code-review pair"""
    # Combine code and comment
    text = code_snippet + " [SEP] " + review_comment
    
    # Tokenize
    inputs = tokenizer(
        text,
        truncation=True,
        padding=True,
        max_length=512,
        return_tensors="pt"
    )
    
    # Predict
    with torch.no_grad():
        outputs = model(**inputs)
        probabilities = torch.softmax(outputs.logits, dim=-1)
        predicted_class = torch.argmax(probabilities, dim=-1).item()
    
    # Get confidence scores
    confidence_scores = {
        SEVERITY_LABELS[i]: probabilities[0][i].item()
        for i in range(len(SEVERITY_LABELS))
    }
    
    return SEVERITY_LABELS[predicted_class], confidence_scores

def main():
    print("=" * 50)
    print("🔮 Code Review Severity Prediction")
    print("=" * 50)
    
    # Load model
    model, tokenizer = load_model()
    if model is None:
        return
    
    # Example predictions
    examples = [
        {
            "code": "def calc(x,y):\n    return x+y",
            "comment": "Function name should be more descriptive."
        },
        {
            "code": "query = f\"SELECT * FROM users WHERE id = {user_id}\"",
            "comment": "SQL injection vulnerability detected."
        },
        {
            "code": "result = [i*2 for i in range(1000)]",
            "comment": "Optimized code using list comprehension."
        }
    ]
    
    print("\n📝 Making predictions on example code snippets...\n")
    
    for i, example in enumerate(examples, 1):
        print(f"Example {i}:")
        print(f"  Code: {example['code'][:50]}...")
        print(f"  Comment: {example['comment']}")
        
        severity, confidence = predict_severity(
            example['code'],
            example['comment'],
            model,
            tokenizer
        )
        
        print(f"  Predicted Severity: {severity}")
        print(f"  Confidence Scores:")
        for label, score in confidence.items():
            print(f"    {label}: {score:.4f}")
        print()

if __name__ == "__main__":
    main()

