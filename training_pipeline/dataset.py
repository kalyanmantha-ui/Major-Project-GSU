"""
Custom Dataset Class for Code Review

This module defines a PyTorch Dataset class that works with
the transformers library for training.
"""

import torch
from torch.utils.data import Dataset

class CodeReviewDataset(Dataset):
    """Dataset class for code review data"""
    
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels
    
    def __getitem__(self, idx):
        item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
        item['labels'] = torch.tensor(self.labels[idx], dtype=torch.long)
        return item
    
    def __len__(self):
        return len(self.labels)



