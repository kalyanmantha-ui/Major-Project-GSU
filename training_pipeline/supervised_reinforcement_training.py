import torch
import torch.nn as nn
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from torch.utils.data import DataLoader, Dataset
import pandas as pd
import random
import os

print("="*60)
print("🧠 Launching Explicit Supervised Loop Training (With Penalization)...")
print("="*60)

# 1. Generate Extreme Structural Dataset (Nested Loops vs Single Loops vs LogN)
data = []
def get_var(base): return f"{base}_{random.randint(1,1000)}"

# Class 0: O(1)
for _ in range(500):
    v = get_var("x")
    data.append({"code": f"def calc({v}): return {v} * 2 + 5", "label": 0})
    data.append({"code": f"var calc = function({v}) {{ return {v} * 2 + 5; }};", "label": 0})

# Class 1: O(log N) - Binary Search & Tree Traversal
for _ in range(500):
    arr, trg = get_var("arr"), get_var("target")
    code = f"def search({arr}, {trg}):\n    l, r = 0, len({arr})-1\n    while l <= r:\n        m = (l+r)//2\n        if {arr}[m] == {trg}: return m\n        elif {arr}[m] < {trg}: l = m + 1\n        else: r = m - 1\n    return -1"
    data.append({"code": code, "label": 1})

# Class 2: O(N) - Single Loops (Optimal Maps)
for _ in range(500):
    arr = get_var("nums")
    code = f"def optimal({arr}):\n    res = 0\n    for num in {arr}:\n        res += num\n    return res"
    data.append({"code": code, "label": 2})
    code2 = f"def twoSum({arr}, target):\n    seen = {{}}\n    for i, num in enumerate({arr}):\n        if target - num in seen:\n            return [seen[target - num], i]\n        seen[num] = i"
    data.append({"code": code2, "label": 2})

# Class 3: O(N^2) - Explicit Nested Loops (Suboptimal / Brute Force)
for _ in range(500):
    arr = get_var("nums")
    code1 = f"def brute_force({arr}):\n    res = []\n    for i in range(len({arr})):\n        for j in range(i+1, len({arr})):\n            if {arr}[i] == {arr}[j]:\n                res.append(i)\n    return res"
    data.append({"code": code1, "label": 3})
    code2 = f"var bruteForceJS = function({arr}) {{\n    let res = [];\n    for(let i=0; i<{arr}.length; i++) {{\n        for(let j=i+1; j<{arr}.length; j++) {{\n            if({arr}[i] === {arr}[j]) return true;\n        }}\n    }}\n    return false;\n}};"
    data.append({"code": code2, "label": 3})

print(f"Generated {len(data)} raw extreme structured algorithms.")

class CodeDataset(Dataset):
    def __init__(self, data, tokenizer, max_length=256):
        self.data = data
        self.tokenizer = tokenizer
        self.max_length = max_length
        
    def __len__(self): return len(self.data)
    
    def __getitem__(self, idx):
        item = self.data[idx]
        encodings = self.tokenizer(item['code'], truncation=True, padding='max_length', max_length=self.max_length, return_tensors='pt')
        return {
            'input_ids': encodings['input_ids'].squeeze(0),
            'attention_mask': encodings['attention_mask'].squeeze(0),
            'labels': torch.tensor(item['label'], dtype=torch.long)
        }

model_name = "microsoft/codebert-base"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=4)

# Set up PyTorch ecosystem
device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
print(f"Using device: {device}")
model.to(device)

optimizer = torch.optim.AdamW(model.parameters(), lr=2e-5)
criterion = nn.CrossEntropyLoss()

dataset = CodeDataset(data, tokenizer)
dataloader = DataLoader(dataset, batch_size=8, shuffle=True)

epochs = 2
classes = ["O(1)", "O(log N)", "O(N)", "O(N^2)"]

print("\n🚀 Beginning Supervised Training Loop...")

model.train()
for epoch in range(epochs):
    epoch_loss = 0
    correct_guesses = 0
    total_guesses = 0
    
    for step, batch in enumerate(dataloader):
        optimizer.zero_grad()
        
        input_ids = batch['input_ids'].to(device)
        attention_mask = batch['attention_mask'].to(device)
        labels = batch['labels'].to(device)
        
        # Model makes a prediction
        outputs = model(input_ids, attention_mask=attention_mask)
        logits = outputs.logits
        predictions = torch.argmax(logits, dim=-1)
        
        # Supervised explicit check against Ground Truth
        loss = criterion(logits, labels)
        
        for i in range(len(labels)):
            total_guesses += 1
            if predictions[i] == labels[i]:
                correct_guesses += 1
            elif step % 10 == 0 and i == 0: 
                # Print explicit penalization to console for the user to see the reasoning
                print(f"[Epoch {epoch+1} / Step {step}] Model guessed {classes[predictions[i]]}, but Truth is {classes[labels[i]]} (Nested Loop / Optimal mismatch). Penalizing Weights...")
                
        # PENALIZE THE WEIGHTS (Backpropagation)
        loss.backward()
        optimizer.step()
        
        epoch_loss += loss.item()
        
        if step % 50 == 0:
            print(f"Epoch {epoch+1} | Step {step}/{len(dataloader)} | Current Accuracy: {(correct_guesses/total_guesses)*100:.2f}% | Loss: {loss.item():.4f}")

print("\n✅ Training Complete. The model has successfully been supervised and penalized on Nested Loop structures.")

save_path = "./models/complexity_model/"
os.makedirs(save_path, exist_ok=True)
model.save_pretrained(save_path)
tokenizer.save_pretrained(save_path)
print(f"Saved explicitly supervised weights to {save_path}")
