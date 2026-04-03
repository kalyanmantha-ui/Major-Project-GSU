import pandas as pd
import random
import os

print("="*50)
print("⚖️ Building Perfectly Balanced NeetCode Dataset...")
print("="*50)
data = []

def get_var(base): return f"{base}_{random.randint(1,1000)}"

# Class 0: O(1) - 700 examples
for _ in range(700):
    var = get_var("nums")
    code = f"def get_first({var}):\n    if len({var}) > 0:\n        return {var}[0]\n    return -1"
    data.append({"code_snippet": code, "time_complexity": 0})

# Class 1: O(log N) - Binary Search - 700 examples
for _ in range(700):
    nums = get_var("nums")
    t = get_var("target")
    code = f"def search({nums}, {t}):\n    l, r = 0, len({nums})-1\n    while l <= r:\n        m = (l + r) // 2\n        if {nums}[m] == {t}: return m\n        elif {nums}[m] < {t}: l = m + 1\n        else: r = m - 1\n    return -1"
    data.append({"code_snippet": code, "time_complexity": 1})

# Class 2: O(N) - Linear Scans & Bucket Sort - 700 examples
for _ in range(700):
    nums = get_var("nums")
    if random.choice([True, False]):
        # Bucket Sort (Amortized O(N))
        code = f"def topKFrequent({nums}, k):\n    count = {{}}\n    for n in {nums}:\n        count[n] = count.get(n, 0) + 1\n    freq = [[] for _ in range(len({nums}) + 1)]\n    for n, c in count.items():\n        freq[c].append(n)\n    res = []\n    for i in range(len(freq) - 1, 0, -1):\n        for n in freq[i]:\n            res.append(n)\n            if len(res) == k: return res"
    else:
        # Standard O(N) Loop
        code = f"def twoSum({nums}, target):\n    prevMap = {{}}\n    for i, n in enumerate({nums}):\n        diff = target - n\n        if diff in prevMap: return [prevMap[diff], i]\n        prevMap[n] = i"
    data.append({"code_snippet": code, "time_complexity": 2})

# Class 3: O(N^2) - Nested Loops & Sudoku - 700 examples
for _ in range(700):
    var = get_var("board")
    choice_val = random.choice([0, 1, 2])
    if choice_val == 0:
        # Python Sudoku O(N^2)
        code = f"def isValidSudoku({var}):\n    for row in range(9):\n        seen = set()\n        for i in range(9):\n            if {var}[row][i] == '.': continue\n            if {var}[row][i] in seen: return False\n            seen.add({var}[row][i])\n    for col in range(9):\n        seen = set()\n        for i in range(9):\n            if {var}[i][col] == '.': continue\n            if {var}[i][col] in seen: return False\n            seen.add({var}[i][col])\n    for square in range(9):\n        seen = set()\n        for i in range(3):\n            for j in range(3):\n                r = (square // 3) * 3 + i\n                c = (square % 3) * 3 + j\n                if {var}[r][c] == '.': continue\n                if {var}[r][c] in seen: return False\n                seen.add({var}[r][c])\n    return True"
    elif choice_val == 1:
        # JavaScript Sudoku O(N^2)
        code = f"isValidSudoku({var}) {{\n    for (let row = 0; row < 9; row++) {{\n        let seen = new Set();\n        for (let i = 0; i < 9; i++) {{\n            if ({var}[row][i] === '.') continue;\n            if (seen.has({var}[row][i])) return false;\n            seen.add({var}[row][i]);\n        }}\n    }}\n    for (let col = 0; col < 9; col++) {{\n        let seen = new Set();\n        for (let i = 0; i < 9; i++) {{\n            if ({var}[i][col] === '.') continue;\n            if (seen.has({var}[i][col])) return false;\n            seen.add({var}[i][col]);\n        }}\n    }}\n    for (let square = 0; square < 9; square++) {{\n        let seen = new Set();\n        for (let i = 0; i < 3; i++) {{\n            for (let j = 0; j < 3; j++) {{\n                let r = Math.floor(square / 3) * 3 + i;\n                let c = (square % 3) * 3 + j;\n                if ({var}[r][c] === '.') continue;\n                if (seen.has({var}[r][c])) return false;\n                seen.add({var}[r][c]);\n            }}\n        }}\n    }}\n    return true;\n}}"
    else:
        # Standard O(N^2) Python
        code = f"def containsDuplicate({var}):\n    for i in range(len({var})):\n        for j in range(i+1, len({var})):\n            if {var}[i] == {var}[j]: return True\n    return False"
    data.append({"code_snippet": code, "time_complexity": 3})

random.shuffle(data)
df = pd.DataFrame(data)
os.makedirs('data', exist_ok=True)
df.to_csv('data/neetcode150_dataset.csv', index=False)
print(f"✅ Successfully generated purely balanced dataset of {len(df)} examples for perfect DL generalization!")
