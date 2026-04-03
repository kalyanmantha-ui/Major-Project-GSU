import os
import json
import csv
import random

# Fix random seed for reproducibility
random.seed(42)

input_file = os.path.join("CodeComplex-Data", "python_data.jsonl")
output_file = os.path.join("data", "codecomplex.csv")

# Only keep these classes to match the existing model architecture
label_mapping = {
    "constant": "O(1)",
    "logn": "O(log N)",
    "linear": "O(N)",
    "quadratic": "O(N^2)"
}

dataset_by_class = {
    "O(1)": [],
    "O(log N)": [],
    "O(N)": [],
    "O(N^2)": []
}

print(f"Reading {input_file}...")
with open(input_file, 'r', encoding='utf-8') as f:
    for line in f:
        data = json.loads(line)
        comp = data.get("complexity")
        if comp in label_mapping:
            target_class = label_mapping[comp]
            # Replace newlines with spaces or keep them? The code should be kept as is.
            code = data.get("src", "")
            dataset_by_class[target_class].append(code)

print("Class distribution before balancing:")
for k, v in dataset_by_class.items():
    print(f"  {k}: {len(v)} samples")

# Find the minimum to perfectly balance
min_samples = min(len(v) for v in dataset_by_class.values())
if min_samples == 0:
    print("ERROR: One of the classes is empty. Check mapping.")
    exit(1)

print(f"Balancing to {min_samples} samples per class to prevent bias.")

import ast
import re

balanced_dataset = []
for k, v in dataset_by_class.items():
    sampled = random.sample(v, min_samples)
    for code in sampled:
        max_depth = 0
        space_comp = "O(1)"
        try:
            tree = ast.parse(code)
            def get_loop_depth(node):
                depth = 0
                if getattr(node, '_is_constant_loop', False):
                    return 0
                if isinstance(node, (ast.For, ast.While, ast.AsyncFor)):
                    depth = 1
                    if isinstance(node, ast.For) and isinstance(node.iter, ast.Call):
                        if hasattr(node.iter.func, 'id') and node.iter.func.id == 'range':
                            if all(isinstance(arg, ast.Constant) for arg in node.iter.args):
                                depth = 0
                max_child = 0
                for child in ast.iter_child_nodes(node):
                    max_child = max(max_child, get_loop_depth(child))
                return depth + max_child
                
            max_depth = get_loop_depth(tree)
            
            def check_space_O_N(n, in_loop=False):
                if isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)): return True
                if isinstance(n, (ast.For, ast.While, ast.AsyncFor)): in_loop = True
                if in_loop and isinstance(n, ast.Call):
                    if isinstance(n.func, ast.Attribute) and n.func.attr in ('append', 'add', 'extend', 'insert', 'update'): return True
                for child in ast.iter_child_nodes(n):
                    if check_space_O_N(child, in_loop): return True
                return False
                
            space_comp = "O(N)" if check_space_O_N(tree) else "O(1)"
        except SyntaxError:
            pass # Ignore syntax error for non-python or malformed snippets

        has_sort = ".sort(" in code or "sorted(" in code or ".sort()" in code
        has_heap = "heapq.heappush" in code or "PriorityQueue" in code
        
        hints = []
        if max_depth > 0: hints.append(f"[DEPTH_{max_depth}]")
        if has_sort: hints.append("[HAS_SORT]")
        if has_heap: hints.append("[HAS_HEAP]")
        if space_comp == "O(N)": hints.append("[SPACE_O_N]")
        
        hint_str = " ".join(hints)
        injected = hint_str + "\n" + code if hint_str else code
        
        balanced_dataset.append({"code_snippet": injected, "time_complexity": k})

# Shuffle the combined dataset
random.shuffle(balanced_dataset)

os.makedirs(os.path.dirname(output_file), exist_ok=True)

print(f"Writing {len(balanced_dataset)} samples to {output_file}...")
with open(output_file, 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=["code_snippet", "time_complexity"])
    writer.writeheader()
    for row in balanced_dataset:
        writer.writerow(row)

print("Conversion complete!")
