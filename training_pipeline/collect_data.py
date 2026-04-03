"""
Dataset Collection Script (UPDATE 2)

This script helps collect and prepare code review datasets.
It can:
1. Download sample datasets
2. Create synthetic data for testing
3. Format data into required CSV structure
"""

import pandas as pd
import os
import config

DATA_DIR = config.DATA_DIR

def create_sample_dataset():
    """
    Create a sample dataset for testing purposes.
    In production, you would collect real data from:
    - GitHub Pull Requests
    - CodeReview datasets
    - CodeBERT/CodeT5 corpora
    """
    print("📚 Creating sample dataset...")
    
    # Sample data structure
    sample_data = {
        'code_snippet': [
            # Example 1: Readability issue
            "def calc(x,y):\n    return x+y",
            "def calculate_sum(x, y):\n    return x + y",
            
            # Example 2: Bug - missing return
            "def get_value(data):\n    if data:\n        return data.value",
            "def get_value(data):\n    if data:\n        return data.value\n    return None",
            
            # Example 3: Security issue
            "query = f\"SELECT * FROM users WHERE id = {user_id}\"",
            "query = \"SELECT * FROM users WHERE id = %s\"\n# Use parameterized queries",
            
            # Example 4: Optimization
            "result = []\nfor i in range(1000):\n    result.append(i*2)",
            "result = [i*2 for i in range(1000)]",
            
            # Example 5: Code style
            "if x==5:print('yes')",
            "if x == 5:\n    print('yes')",
        ],
        'review_comment': [
            "Function name should be more descriptive. Use 'calculate_sum' instead of 'calc'.",
            "Good improvement in readability.",
            "Missing return statement for the else case. This could cause NoneType errors.",
            "Good fix. Now handles None case properly.",
            "SQL injection vulnerability. Use parameterized queries instead of string formatting.",
            "Security best practice applied correctly.",
            "List comprehension is more Pythonic and efficient than explicit loop.",
            "Optimized code is cleaner and faster.",
            "Follow PEP 8 style guide: add spaces around operators and proper indentation.",
            "Code style improved according to Python conventions.",
        ],
        'intent': [
            "Readability Improvement",
            "Readability Improvement",
            "Bug Fix",
            "Bug Fix",
            "Security Issue",
            "Security Issue",
            "Optimization",
            "Optimization",
            "Code Style",
            "Code Style",
        ],
        'severity': [
            "Minor",
            "Minor",
            "Critical",
            "Critical",
            "Critical",
            "Critical",
            "Moderate",
            "Moderate",
            "Minor",
            "Minor",
        ]
    }
    
    df = pd.DataFrame(sample_data)
    
    # Split into train/val/test (80/10/10)
    train_df = df.sample(frac=0.8, random_state=42)
    remaining = df.drop(train_df.index)
    val_df = remaining.sample(frac=0.5, random_state=42)
    test_df = remaining.drop(val_df.index)
    
    # Save to CSV
    os.makedirs(DATA_DIR, exist_ok=True)
    train_df.to_csv(os.path.join(DATA_DIR, "train.csv"), index=False)
    val_df.to_csv(os.path.join(DATA_DIR, "val.csv"), index=False)
    test_df.to_csv(os.path.join(DATA_DIR, "test.csv"), index=False)
    
    print(f"✅ Sample dataset created!")
    print(f"   Train: {len(train_df)} samples")
    print(f"   Val: {len(val_df)} samples")
    print(f"   Test: {len(test_df)} samples")
    print(f"\n📝 Note: This is a small sample dataset for testing.")
    print(f"   For production, collect real data from:")
    print(f"   - GitHub Pull Requests")
    print(f"   - CodeReview datasets")
    print(f"   - CodeBERT/CodeT5 fine-tuning corpora")

def download_github_dataset():
    """
    Placeholder for downloading real datasets from GitHub or other sources.
    You can implement this to fetch actual code review data.
    """
    print("📥 This function would download real datasets from:")
    print("   - GitHub API (Pull Requests)")
    print("   - Hugging Face datasets")
    print("   - CodeReview datasets")
    print("\n   For now, using sample dataset...")
    pass

if __name__ == "__main__":
    print("=" * 50)
    print("📚 Dataset Collection (UPDATE 2)")
    print("=" * 50)
    print()
    
    # Create sample dataset for testing
    create_sample_dataset()
    
    print("\n✅ Dataset collection complete!")
    print("   Next step: Run preprocess.py to tokenize the data")

