# 🚀 Quick Start Guide

## Step-by-Step Execution

### Step 1: Install Dependencies (if not already done)
```bash
pip3 install -r requirements.txt --break-system-packages
```

### Step 2: Create Dataset
```bash
python3 collect_data.py
```
**What it does:** Creates sample train/val/test CSV files in `data/` folder

### Step 3: Preprocess Data
```bash
python3 preprocess.py
```
**What it does:** Tokenizes code snippets and comments, saves preprocessed data

### Step 4: Train the Model
```bash
python3 train.py
```
**What it does:** 
- Loads baseline CodeBERT model (UPDATE 4)
- Fine-tunes on your dataset (UPDATE 5)
- Saves trained model to `models/fine_tuned/`

### Step 5: Evaluate Model
```bash
python3 evaluate.py
```
**What it does:** Tests the model on test set and shows accuracy/F1 scores

### Step 6: Make Predictions
```bash
python3 inference.py
```
**What it does:** Shows example predictions on new code snippets

---

## 🔍 Quick Test (Run Everything)

Run this to test the complete pipeline:
```bash
python3 collect_data.py && python3 preprocess.py && python3 train.py
```

---

## 📊 View Results

After training, check:
- **Model:** `models/fine_tuned/` - Your trained model
- **Results:** `results/` - Training logs and checkpoints
- **Data:** `data/` - Your datasets
- **Preprocessed:** `preprocessed/` - Tokenized data

---

## 🧪 Test Individual Components

### Test Dataset Creation
```bash
python3 collect_data.py
cat data/train.csv  # View the dataset
```

### Test Preprocessing
```bash
python3 preprocess.py
ls -lh preprocessed/  # Check preprocessed files
```

### Test Training (takes ~20-30 seconds)
```bash
python3 train.py
```

### Test Inference
```bash
python3 inference.py
```



