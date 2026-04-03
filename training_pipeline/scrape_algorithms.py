import pandas as pd
import random
import os

print("Generating synthetic algorithmic complexity dataset...")

data = []

# O(1) Examples
for _ in range(200):
    var1 = f"x_{random.randint(1,100)}"
    var2 = f"y_{random.randint(1,100)}"
    code = f"def compute_{random.randint(1,1000)}({var1}, {var2}):\n    return {var1} + {var2} * {random.randint(1,10)}"
    data.append({"code_snippet": code, "time_complexity": 0}) # 0: O(1)

# O(log N) Examples
for _ in range(200):
    var = f"n_{random.randint(1,100)}"
    code = f"def search_{random.randint(1,1000)}({var}):\n    res = 0\n    while {var} > 0:\n        {var} //= 2\n        res += 1\n    return res"
    data.append({"code_snippet": code, "time_complexity": 1}) # 1: O(log N)

# O(N) Examples
for _ in range(200):
    var = f"arr_{random.randint(1,100)}"
    code = f"def linear_{random.randint(1,1000)}({var}):\n    res = 0\n    for i in range(len({var})):\n        res += {var}[i]\n    return res"
    data.append({"code_snippet": code, "time_complexity": 2}) # 2: O(N)

# O(N^2) Examples
for _ in range(200):
    var = f"matrix_{random.randint(1,100)}"
    code = f"def nested_{random.randint(1,1000)}({var}):\n    res = 0\n    for i in range(len({var})):\n        for j in range(len({var}[i])):\n            res += {var}[i][j]\n    return res"
    data.append({"code_snippet": code, "time_complexity": 3}) # 3: O(N^2)

# Bucket Sort Amortized O(N) Examples
for _ in range(200):
    code = f"def bucket_{random.randint(1,1000)}(nums):\n    buckets = [[] for _ in range(len(nums)+1)]\n    for n in nums:\n        buckets[n].append(n)\n    ans = []\n    for i in range(len(buckets)):\n        for j in range(len(buckets[i])):\n            ans.append(buckets[i][j])\n    return ans"
    data.append({"code_snippet": code, "time_complexity": 2}) # 2: O(N)

# Shuffle and Save
random.shuffle(data)
df = pd.DataFrame(data)

os.makedirs('data', exist_ok=True)
df.to_csv('data/complexity_dataset.csv', index=False)

print(f"Successfully generated {len(df)} examples to 'data/complexity_dataset.csv'.")
