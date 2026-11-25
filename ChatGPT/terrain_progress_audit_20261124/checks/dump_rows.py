import json

path = r"ChatGPT/world_model/obligations/REGISTRY.json"
with open(path, encoding="utf-8") as f:
    data = json.load(f)
obs = data["obligations"]

targets = [
    "AUTHOR_RULINGS_2026-09-24_R89.md",
    "AUTHOR_RULINGS_2026-09-26_R100.md",
    "AUTHOR_RULINGS_2026-10-02_R121.md",
    "AUTHOR_RULINGS_2026-10-04_R127.md",
    "AUTHOR_RULINGS_2026-10-06_R139.md",
    "AUTHOR_RULINGS_2026-10-28_R151.md",
    "ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md",
]

for t in targets:
    print("="*100)
    print(t)
    rows = [o for o in obs if o.get("source_file") == t]
    rows.sort(key=lambda o: o.get("source_line") or 0)
    for o in rows:
        print(f"  {o['obligation_id']:<20} id={o['source_id']:<14} line={o.get('source_line')!s:<6} status={o['status']:<14} place={o.get('place')}")
        print(f"      decision: {o.get('decision')}")
        if o.get('status_reason'):
            print(f"      status_reason: {o.get('status_reason')}")
    print(f"  TOTAL: {len(rows)}")
