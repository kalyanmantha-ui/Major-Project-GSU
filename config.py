"""
Configuration File - All configurable parameters

Modify these values to customize the training and preprocessing pipeline.
"""

# Model Configuration
MODEL_NAME = "microsoft/codebert-base"  # Can change to: "microsoft/codet5-base", "Salesforce/codet5p-220m", etc.
NUM_LABELS_SEVERITY = 3  # Number of severity classes: Critical, Moderate, Minor
NUM_LABELS_INTENT = 5  # Number of intent classes (if implementing intent classification)

# Path Configuration
DATA_DIR = "./data"
PREPROCESSED_DIR = "./preprocessed"
MODEL_SAVE_DIR = "./models/fine_tuned"
OUTPUT_DIR = "./results"

# Preprocessing Configuration
MAX_LENGTH = 512  # Maximum sequence length for tokenization
TRAIN_SPLIT = 0.8  # Train/validation split ratio
VAL_SPLIT = 0.1  # Validation/test split ratio

# Training Configuration
NUM_TRAIN_EPOCHS = 3
PER_DEVICE_TRAIN_BATCH_SIZE = 4
PER_DEVICE_EVAL_BATCH_SIZE = 4
LEARNING_RATE = 5e-5
WARMUP_STEPS = 2
WEIGHT_DECAY = 0.01
SAVE_TOTAL_LIMIT = 2  # Number of checkpoints to keep

# Evaluation Configuration
EVAL_STRATEGY = "epoch"  # "epoch" or "steps"
SAVE_STRATEGY = "epoch"  # "epoch" or "steps"
LOGGING_STEPS = 1

# Severity Labels (must match NUM_LABELS_SEVERITY)
SEVERITY_LABELS = ["Critical", "Moderate", "Minor"]

# Intent Labels (if implementing intent classification)
INTENT_LABELS = [
    "Readability Improvement",
    "Bug Fix",
    "Optimization",
    "Security Issue",
    "Code Style"
]



