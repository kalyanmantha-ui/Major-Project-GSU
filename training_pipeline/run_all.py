#!/usr/bin/env python3
"""
Quick Test Script - Run the complete pipeline
"""

import subprocess
import sys
import os

def run_command(cmd, description):
    """Run a command and show output"""
    print("\n" + "=" * 60)
    print(f"▶️  {description}")
    print("=" * 60)
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr and result.returncode != 0:
        print(f"⚠️  Error: {result.stderr}", file=sys.stderr)
    return result.returncode == 0

def main():
    print("🚀 AI Code Review System - Complete Pipeline Test")
    print("=" * 60)
    
    steps = [
        ("python3 collect_data.py", "Step 1: Creating dataset"),
        ("python3 preprocess.py", "Step 2: Preprocessing data"),
        ("python3 train.py", "Step 3: Training model (UPDATE 4 & 5)"),
        ("python3 inference.py", "Step 4: Testing predictions"),
    ]
    
    for cmd, desc in steps:
        if not run_command(cmd, desc):
            print(f"\n❌ Failed at: {desc}")
            sys.exit(1)
    
    print("\n" + "=" * 60)
    print("✅ All steps completed successfully!")
    print("=" * 60)
    print("\n📁 Check these directories:")
    print("   - data/          → Your datasets")
    print("   - preprocessed/  → Tokenized data")
    print("   - models/fine_tuned/ → Trained model")
    print("   - results/       → Training logs")

if __name__ == "__main__":
    main()



