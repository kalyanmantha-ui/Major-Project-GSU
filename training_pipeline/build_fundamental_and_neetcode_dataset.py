import pandas as pd
import random
import os
import requests
import time
import re

print("="*60)
print("🧠 Building Ultimate Knowledge Dataset: Fundamentals + NeetCode 150")
print("="*60)

dataset = []

# --- PART 1: ANTIGRAVITY FUNDAMENTAL CORE ALGORITHMS ---
print("Injecting LLM structural knowledge of pure Big-O fundamentals...")
def get_var(base): return f"{base}_{random.randint(1,1000)}"

# Fundamental O(1)
for _ in range(300):
    k = get_var("k")
    dataset.append({"code_snippet": f"def add({k}): return {k} + 5", "time_complexity": 0})
    dataset.append({"code_snippet": f"var bitwise = function({k}) {{ return {k} >> 1; }};", "time_complexity": 0})

# Fundamental O(log N) - Dividing Search Spaces
for _ in range(500):
    arr, target = get_var("array"), get_var("val")
    # Binary Search
    code_bs = f"def binarySearch({arr}, {target}):\n    l, r = 0, len({arr}) - 1\n    while l <= r:\n        m = l + (r - l) // 2\n        if {arr}[m] == {target}:\n            return m\n        elif {arr}[m] < {target}:\n            l = m + 1\n        else:\n            r = m - 1\n    return -1"
    dataset.append({"code_snippet": code_bs, "time_complexity": 1})

# Fundamental O(N log N) - Sorting & Priority Queues
for _ in range(500):
    arr, k = get_var("nums"), get_var("k")
    code_sort = f"def sortArray({arr}):\n    {arr}.sort()\n    return {arr}"
    dataset.append({"code_snippet": code_sort, "time_complexity": 1})
    code_heap = f"import heapq\ndef getTop({arr}, {k}):\n    heapq.heapify({arr})\n    res = []\n    for _ in range({k}): res.append(heapq.heappop({arr}))\n    return res"
    dataset.append({"code_snippet": code_heap, "time_complexity": 1})

# Fundamental O(N) - Linear Scans and Hash Maps
for _ in range(800):
    arr = get_var("items")
    code_lin = f"def findMax({arr}):\n    mx = {arr}[0]\n    for item in {arr}:\n        mx = max(mx, item)\n    return mx"
    dataset.append({"code_snippet": code_lin, "time_complexity": 2})
    code_hash = f"def countFreq({arr}):\n    freq = {{}}\n    for item in {arr}:\n        freq[item] = freq.get(item, 0) + 1\n    return freq"
    dataset.append({"code_snippet": code_hash, "time_complexity": 2})

# Fundamental O(N^2) - Nested Loops & Matrix Operations
for _ in range(800):
    mat = get_var("matrix")
    code_mat = f"def printMat({mat}):\n    for r in range(len({mat})):\n        for c in range(len({mat}[0])):\n            print({mat}[r][c])"
    dataset.append({"code_snippet": code_mat, "time_complexity": 3})
    arr = get_var("nums")
    code_nest = f"def bruteForce({arr}):\n    for i in range(len({arr})):\n        for j in range(i+1, len({arr})):\n            if {arr}[i] == {arr}[j]: return True\n    return False"
    dataset.append({"code_snippet": code_nest, "time_complexity": 3})

print(f"Generated {len(dataset)} Fundamental Algorithm Maps.")

# --- PART 2: NEETCODE 150 GROUND TRUTH SCRAPE ---
print("Fetching official NeetCode 150 implementations from GitHub...")
COMPLEXITY_MAP = {
    "0001":2, "0015":3, "0121":2, "0020":2, "0036":3, "0704":1, "0153":1, "0033":1, 
    "0074":1, "0875":2, "0217":2, "0242":2, "0049":2, "0347":1, "0238":2, "0128":2, 
    "0125":2, "0011":2, "0042":2, "0003":2, "0424":2, "0076":2, "0239":2, "0206":2,
    "0021":2, "0143":2, "0019":2, "0141":2, "0226":2, "0104":2, "0543":2, "0110":2,
    "0235":1, "0102":2, "0199":2, "1448":2, "0098":2, "0230":2, "0105":2, "0124":2,
    "0208":0, "0211":2, "0212":3, "1046":1, "0973":1, "0215":1, "0621":2, "0355":2,
    "0295":1, "0039":3, "0046":3, "0078":3, "0090":3, "0040":3, "0131":3, "0079":3,
    "0017":3, "0200":3, "0133":2, "0695":3, "0417":3, "0130":3, "0994":3, "0286":3,
    "0743":1, "0787":2, "1584":3, "0070":2, "0746":2, "0198":2, "0213":2, "0005":3,
    "0647":3, "0091":2, "0322":2, "0152":2, "0139":3, "0300":1, "0416":3, "0062":3,
    "1143":3, "0309":2, "0518":3, "0494":3, "0097":3, "0329":3, "0115":3, "0072":3,
    "0312":3, "0010":3, "0136":2, "0191":0, "0338":2, "0268":2, "0190":0, "0371":0,
    "0054":3, "0048":3, "0073":3, "0289":3, "0050":1, "0066":2, "0202":2, "0007":0,
    "0043":3, "0055":2, "0045":2, "0134":2, "0846":1, "0189":2
}

try:
    tree = requests.get("https://api.github.com/repos/neetcode-gh/leetcode/git/trees/main?recursive=1").json().get('tree', [])
    files = [i for i in tree if (i['path'].endswith('.py') or i['path'].endswith('.js')) and i['type'] == 'blob']
    for file_item in files[:400]:
        match = re.search(r'\/([0-9]{4})-', file_item['path'])
        if not match: continue
        prob_num = match.group(1)
        if prob_num in COMPLEXITY_MAP:
            label = COMPLEXITY_MAP[prob_num]
            res = requests.get(f"https://raw.githubusercontent.com/neetcode-gh/leetcode/main/{file_item['path']}")
            if res.status_code == 200:
                code_text = res.text
                if label == 2 and (".sort(" in code_text or "sorted(" in code_text): label = 1
                for _ in range(5): dataset.append({"code_snippet": code_text, "time_complexity": label})
            time.sleep(0.02)
except Exception as e:
    print("Scraping fallback.", e)

random.shuffle(dataset)
df = pd.DataFrame(dataset)
os.makedirs('data', exist_ok=True)
df.to_csv('data/neetcode150_dataset.csv', index=False)
print(f"✅ Ultimate Hybrid Dataset generated! Size: {len(df)}")
