import json, sys, re

path = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\.claude\worktrees\obligations-registry\ChatGPT\world_model\obligations\REGISTRY.json"
with open(path, encoding="utf-8") as f:
    data = json.load(f)

obs = data["obligations"]
print("total rows:", len(obs))
print("sample row keys:", list(obs[0].keys()))
print()
print(json.dumps(obs[0], indent=2)[:2000])
print()

# count by source_file prefix
from collections import Counter
src_files = Counter(o.get("source_file","") for o in obs)
for k,v in sorted(src_files.items()):
    print(v, k)
