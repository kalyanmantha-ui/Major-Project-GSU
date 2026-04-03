import pandas as pd
import random
import os
import torch
import torch.nn as nn
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from torch.utils.data import DataLoader, Dataset

print("="*60)
print("🌲 Building and Training Explicit Tree Structure Specialist Dataset")
print("="*60)

dataset = []
def get_var(base): return f"{base}_{random.randint(1,1000)}"

# 1. O(N) Tree Traversals (DFS / BFS touching all nodes)
for _ in range(1500):
    node = get_var("root")
    # Recursive DFS
    code_dfs = f"def dfs({node}):\n    if not {node}: return 0\n    return 1 + dfs({node}.left) + dfs({node}.right)"
    dataset.append({"code": code_dfs, "label": 2}) # O(N)
    
    # Iterative BFS
    queue = get_var("q")
    code_bfs = f"def bfs({node}):\n    if not {node}: return\n    {queue} = collections.deque([{node}])\n    while {queue}:\n        curr = {queue}.popleft()\n        if curr.left: {queue}.append(curr.left)\n        if curr.right: {queue}.append(curr.right)"
    dataset.append({"code": code_bfs, "label": 2}) # O(N)
    
    # Preorder / Postorder (JS)
    code_pre = f"var preorder = function({node}, res) {{\n    if(!{node}) return;\n    res.push({node}.val);\n    preorder({node}.left, res);\n    preorder({node}.right, res);\n}};"
    dataset.append({"code": code_pre, "label": 2}) # O(N)

# 2. O(log N) Binary Search Tree operations (Only goes down ONE path)
for _ in range(1500):
    node, val = get_var("root"), get_var("val")
    # Iterative BST Search
    code_bst = f"def searchBST({node}, {val}):\n    curr = {node}\n    while curr:\n        if curr.val == {val}: return curr\n        elif curr.val < {val}: curr = curr.right\n        else: curr = curr.left\n    return None"
    dataset.append({"code": code_bst, "label": 1}) # O(log N)
    
    # Recursive BST Search
    code_bst2 = f"def insertIntoBST({node}, {val}):\n    if not {node}: return TreeNode({val})\n    if {val} > {node}.val:\n        {node}.right = insertIntoBST({node}.right, {val})\n    else:\n        {node}.left = insertIntoBST({node}.left, {val})\n    return {node}"
    dataset.append({"code": code_bst2, "label": 1}) # O(log N)

random.shuffle(dataset)

class TreeDataset(Dataset):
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

model_path = "./models/complexity_model/"
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForSequenceClassification.from_pretrained(model_path, num_labels=4)

device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
model.to(device)

optimizer = torch.optim.AdamW(model.parameters(), lr=1e-5) # Smaller learning rate for fine-tuning
criterion = nn.CrossEntropyLoss()

train_dataset = TreeDataset(dataset, tokenizer)
dataloader = DataLoader(train_dataset, batch_size=4, shuffle=True)

epochs = 3
print("\n🚀 Continual Learning: Overriding Tree Vectors...")

model.train()
for epoch in range(epochs):
    correct_guesses = 0
    total_guesses = 0
    
    for step, batch in enumerate(dataloader):
        optimizer.zero_grad()
        
        input_ids = batch['input_ids'].to(device)
        attention_mask = batch['attention_mask'].to(device)
        labels = batch['labels'].to(device)
        
        outputs = model(input_ids, attention_mask=attention_mask)
        logits = outputs.logits
        predictions = torch.argmax(logits, dim=-1)
        
        loss = criterion(logits, labels)
        
        for i in range(len(labels)):
            total_guesses += 1
            if predictions[i] == labels[i]:
                correct_guesses += 1
                
        loss.backward()
        optimizer.step()
        
        if step % 200 == 0:
            print(f"Epoch {epoch+1} | Step {step}/{len(dataloader)} | Tree Accuracy: {(correct_guesses/total_guesses)*100:.2f}% | Loss: {loss.item():.4f}")

model.save_pretrained(model_path)
tokenizer.save_pretrained(model_path)
print(f"\n🌲 Saved explicitly supervised Tree weights to {model_path}")
