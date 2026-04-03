import pandas as pd
import random
import os

print("Generating NeetCode 150 Custom Structural Dataset...")

data = []

def get_random_var(base):
    return f"{base}_{random.randint(1,100)}"

# Problem 1: Contains Duplicate
for _ in range(300):
    var = get_random_var("nums")
    
    # O(N^2) Brute Force
    code_brute = f"def containsDuplicate({var}):\n    for i in range(len({var})):\n        for j in range(i+1, len({var})):\n            if {var}[i] == {var}[j]:\n                return True\n    return False"
    data.append({"code_snippet": code_brute, "time_complexity": 3}) # O(N^2)
    
    # O(N log N) Sorting
    code_sort = f"def containsDuplicate({var}):\n    {var}.sort()\n    for i in range(1, len({var})):\n        if {var}[i] == {var}[i-1]:\n            return True\n    return False"
    data.append({"code_snippet": code_sort, "time_complexity": 1}) # Class 1: O(N log N)
    
    # O(N) Hash Set
    code_hash = f"def containsDuplicate({var}):\n    seen = set()\n    for num in {var}:\n        if num in seen:\n            return True\n        seen.add(num)\n    return False"
    data.append({"code_snippet": code_hash, "time_complexity": 2}) # Class 2: O(N)

# Problem 2: Top K Frequent Elements
for _ in range(300):
    k = get_random_var("k")
    nums = get_random_var("nums")
    
    # O(N log N) Sorting approach
    code_sort = f"def topKFrequent({nums}, {k}):\n    count = {{}}\n    for n in {nums}:\n        count[n] = count.get(n, 0) + 1\n    return sorted(count.keys(), key=lambda x: count[x], reverse=True)[:{k}]"
    data.append({"code_snippet": code_sort, "time_complexity": 1})
    
    # O(N) Bucket Sort (Amortized inner loop)
    code_bucket = f"def topKFrequent({nums}, {k}):\n    count = {{}}\n    for n in {nums}:\n        count[n] = count.get(n, 0) + 1\n    buckets = [[] for _ in range(len({nums}) + 1)]\n    for n, c in count.items():\n        buckets[c].append(n)\n    res = []\n    for i in range(len(buckets) - 1, 0, -1):\n        for n in buckets[i]:\n            res.append(n)\n            if len(res) == {k}:\n                return res"
    data.append({"code_snippet": code_bucket, "time_complexity": 2}) # Class 2: O(N)

# Problem 3: Two Sum
for _ in range(300):
    nums = get_random_var("nums")
    target = get_random_var("target")
    
    # O(N^2)
    code_brute = f"def twoSum({nums}, {target}):\n    for i in range(len({nums})):\n        for j in range(i+1, len({nums})):\n            if {nums}[i] + {nums}[j] == {target}:\n                return [i, j]"
    data.append({"code_snippet": code_brute, "time_complexity": 3})
    
    # O(N) Hash Map
    code_hash = f"def twoSum({nums}, {target}):\n    prevMap = {{}}\n    for i, n in enumerate({nums}):\n        diff = {target} - n\n        if diff in prevMap:\n            return [prevMap[diff], i]\n        prevMap[n] = i"
    data.append({"code_snippet": code_hash, "time_complexity": 2})

# Problem 4: Sliding Window (Longest Substring)
for _ in range(300):
    s = get_random_var("s")
    
    # O(N) Sliding window (Amortized O(N) despite nested while inside for!)
    code_slide = f"def lengthOfLongestSubstring({s}):\n    charSet = set()\n    l = 0\n    res = 0\n    for r in range(len({s})):\n        while {s}[r] in charSet:\n            charSet.remove({s}[l])\n            l += 1\n        charSet.add({s}[r])\n        res = max(res, r - l + 1)\n    return res"
    data.append({"code_snippet": code_slide, "time_complexity": 2}) # Class 2: O(N)

# Problem 5: Valid Sudoku (2D Grid Traversal)
for _ in range(300):
    board = get_random_var("board")
    
    # O(N^2) checking rows, cols, squares
    code_sudoku = f"def isValidSudoku({board}):\n    for row in range(9):\n        seen = set()\n        for i in range(9):\n            if {board}[row][i] == '.': continue\n            if {board}[row][i] in seen: return False\n            seen.add({board}[row][i])\n    for col in range(9):\n        seen = set()\n        for i in range(9):\n            if {board}[i][col] == '.': continue\n            if {board}[i][col] in seen: return False\n            seen.add({board}[i][col])\n    for square in range(9):\n        seen = set()\n        for i in range(3):\n            for j in range(3):\n                r = (square // 3) * 3 + i\n                c = (square % 3) * 3 + j\n                if {board}[r][c] == '.': continue\n                if {board}[r][c] in seen: return False\n                seen.add({board}[r][c])\n    return True"
    data.append({"code_snippet": code_sudoku, "time_complexity": 3}) # Class 3: O(N^2)

random.shuffle(data)
df = pd.DataFrame(data)
os.makedirs('data', exist_ok=True)
df.to_csv('data/neetcode150_dataset.csv', index=False)
print(f"Successfully generated {len(df)} NeetCode architectural examples.")
