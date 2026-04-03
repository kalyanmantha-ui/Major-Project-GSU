import pandas as pd
import random
import os

print("="*60)
print("🚀 Generating Comprehensive Optimal & Suboptimal Dataset...")
print("="*60)

dataset = []

def get_var(base): return f"{base}_{random.randint(1,1000)}"

# Template 1: Two Sum
for _ in range(200):
    nums = get_var("nums")
    trg = get_var("target")
    # Suboptimal O(N^2)
    code_sub = f"def twoSum({nums}, {trg}):\n    for i in range(len({nums})):\n        for j in range(i+1, len({nums})):\n            if {nums}[i] + {nums}[j] == {trg}:\n                return [i, j]"
    dataset.append({"code_snippet": code_sub, "time_complexity": 3})
    
    # Suboptimal JS O(N^2)
    code_sub_js = f"var twoSum = function({nums}, {trg}) {{\n    for(let i = 0; i < {nums}.length; i++) {{\n        for(let j = i+1; j < {nums}.length; j++) {{\n            if ({nums}[i] + {nums}[j] === {trg}) return [i, j];\n        }}\n    }}\n}};"
    dataset.append({"code_snippet": code_sub_js, "time_complexity": 3})
    
    # Optimal O(N) Python
    code_opt = f"def twoSum({nums}, {trg}):\n    prevMap = {{}}\n    for i, n in enumerate({nums}):\n        diff = {trg} - n\n        if diff in prevMap:\n            return [prevMap[diff], i]\n        prevMap[n] = i"
    dataset.append({"code_snippet": code_opt, "time_complexity": 2})

# Template 2: Contains Duplicate
for _ in range(200):
    nums = get_var("nums")
    # Suboptimal O(N^2) Python
    code_sub = f"def containsDuplicate({nums}):\n    for i in range(len({nums})):\n        for j in range(i+1, len({nums})):\n            if {nums}[i] == {nums}[j]: return True\n    return False"
    dataset.append({"code_snippet": code_sub, "time_complexity": 3})
    
    # Suboptimal O(N log N) Sorting Python
    code_sort = f"def containsDuplicate({nums}):\n    {nums}.sort()\n    for i in range(1, len({nums})):\n        if {nums}[i] == {nums}[i-1]: return True\n    return False"
    dataset.append({"code_snippet": code_sort, "time_complexity": 1})
    
    # Suboptimal O(N log N) JS
    code_sort_js = f"var containsDuplicate = function({nums}) {{\n    {nums}.sort((a,b) => a-b);\n    for(let i=1; i < {nums}.length; i++) {{\n        if({nums}[i] === {nums}[i-1]) return true;\n    }}\n    return false;\n}};"
    dataset.append({"code_snippet": code_sort_js, "time_complexity": 1})
    
    # Optimal O(N) Hashset
    code_opt = f"def containsDuplicate({nums}):\n    hashset = set()\n    for n in {nums}:\n        if n in hashset: return True\n        hashset.add(n)\n    return False"
    dataset.append({"code_snippet": code_opt, "time_complexity": 2})

# Template 3: Top K Frequent Elements
for _ in range(200):
    nums = get_var("nums")
    k = get_var("k")
    # Suboptimal O(N log N) Sorting Python
    code_sort = f"def topKFrequent({nums}, {k}):\n    count = {{}}\n    for n in {nums}:\n        count[n] = 1 + count.get(n, 0)\n    arr = []\n    for n, c in count.items():\n        arr.append([c, n])\n    arr.sort()\n    res = []\n    while len(res) < {k}:\n        res.append(arr.pop()[1])\n    return res"
    dataset.append({"code_snippet": code_sort, "time_complexity": 1})

    # Suboptimal O(N log K) Heap Python --> We classify as 1 (O(log N))
    code_heap = f"import heapq\ndef topKFrequent({nums}, {k}):\n    count = {{}}\n    for num in {nums}:\n        count[num] = 1 + count.get(num, 0)\n    heap = []\n    for num in count.keys():\n        heapq.heappush(heap, (count[num], num))\n        if len(heap) > {k}:\n            heapq.heappop(heap)\n    res = []\n    for i in range({k}):\n        res.append(heapq.heappop(heap)[1])\n    return res"
    dataset.append({"code_snippet": code_heap, "time_complexity": 1})

    # Optimal O(N) Bucket Sort Python
    code_bucket = f"def topKFrequent({nums}, {k}):\n    count = {{}}\n    for n in {nums}:\n        count[n] = 1 + count.get(n, 0)\n    freq = [[] for i in range(len({nums}) + 1)]\n    for n, c in count.items():\n        freq[c].append(n)\n    res = []\n    for i in range(len(freq) - 1, 0, -1):\n        for n in freq[i]:\n            res.append(n)\n            if len(res) == {k}: return res"
    dataset.append({"code_snippet": code_bucket, "time_complexity": 2})

# Template 4: Find Minimum in Rotated Sorted Array
for _ in range(200):
    nums = get_var("nums")
    # Suboptimal O(N) Linear Scan
    code_lin = f"def findMin({nums}):\n    res = {nums}[0]\n    for n in {nums}:\n        res = min(res, n)\n    return res"
    dataset.append({"code_snippet": code_lin, "time_complexity": 2})
    
    # Optimal O(log N) Binary Search
    code_bin = f"def findMin({nums}):\n    res = {nums}[0]\n    l, r = 0, len({nums}) - 1\n    while l <= r:\n        if {nums}[l] < {nums}[r]:\n            res = min(res, {nums}[l])\n            break\n        m = (l + r) // 2\n        res = min(res, {nums}[m])\n        if {nums}[m] >= {nums}[l]: l = m + 1\n        else: r = m - 1\n    return res"
    dataset.append({"code_snippet": code_bin, "time_complexity": 1})

# Template 5: Constant Time Ops O(1)
for _ in range(500):
    n = get_var("n")
    code_1 = f"def reverseBits({n}):\n    res = 0\n    for i in range(32):\n        bit = ({n} >> i) & 1\n        res = res | (bit << (31 - i))\n    return res"
    dataset.append({"code_snippet": code_1, "time_complexity": 0})
    code_2 = f"def hammingWeight({n}):\n    res = 0\n    while {n}:\n        n &= (n - 1)\n        res += 1\n    return res"
    dataset.append({"code_snippet": code_2, "time_complexity": 0})

print("⚖️ Shuffling and packaging logic tensors...")
random.shuffle(dataset)
df = pd.DataFrame(dataset)
os.makedirs('data', exist_ok=True)
df.to_csv('data/neetcode150_dataset.csv', index=False)
print(f"📦 Successfully generated {len(df)} Comprehensive Optimal/Suboptimal instances!")
