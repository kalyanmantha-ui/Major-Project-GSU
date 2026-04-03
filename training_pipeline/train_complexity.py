import torch
import pandas as pd
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments
from datasets import Dataset

print("="*50)
print("🚀 AI Complexity Model Fine-Tuning")
print("="*50)

# Load generated data
print("Loading CodeComplex 9000+ real-world dataset...")
df = pd.read_csv('data/codecomplex.csv')

# Map string labels to match the inference indices in app.py
label_map = {"O(1)": 0, "O(log N)": 1, "O(N)": 2, "O(N^2)": 3}
df["time_complexity"] = df["time_complexity"].map(label_map)
df = df.dropna(subset=["time_complexity"]) # drop any unmapped
df["time_complexity"] = df["time_complexity"].astype(int)

dataset = Dataset.from_pandas(df)
dataset = dataset.train_test_split(test_size=0.1)

# Rename label column
dataset = dataset.rename_column("time_complexity", "label")

model_name = "microsoft/graphcodebert-base"
tokenizer = AutoTokenizer.from_pretrained(model_name)

def tokenize_function(examples):
    return tokenizer(examples["code_snippet"], padding="max_length", truncation=True, max_length=512)

print("Tokenizing data...")
tokenized_datasets = dataset.map(tokenize_function, batched=True)

# 4 Classes: O(1), O(log N), O(N), O(N^2)
print("Initializing CodeBERT Base...")
model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=4)

training_args = TrainingArguments(
    output_dir="./results_complexity",
    eval_strategy="epoch",
    learning_rate=2e-5,
    per_device_train_batch_size=4,
    per_device_eval_batch_size=4,
    num_train_epochs=3,
    weight_decay=0.01,
    logging_steps=10
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_datasets["train"],
    eval_dataset=tokenized_datasets["test"],
)

print("Starting training (this may take a few minutes)...")
trainer.train()

print("Saving fine-tuned model...")
model.save_pretrained("./models/complexity_model")
tokenizer.save_pretrained("./models/complexity_model")
print("✅ Done! The 'complexity_model' is ready to reason.")
