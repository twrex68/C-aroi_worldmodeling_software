import json
from collections import Counter, defaultdict
p = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\registry\GENERATION_REGISTRY_20260922_v1.json"
R = json.load(open(p, encoding="utf-8"))
G = R["generations"]
kg = Counter((g["kind"], g["grade"]) for g in G)
for k in sorted({g["kind"] for g in G}):
    print(f"{k:16s}", {gr: kg[(k, gr)] for gr in "ABCD-" if kg[(k, gr)]})
print()
for gr in "DC":
    rows = [g for g in G if g["grade"] == gr and g["kind"] in ("rf1-dir", "rf1-loose", "rf2-dir", "release", "release-sub")]
    print(f"--- grade {gr} data gens: {len(rows)}")
    for g in rows[:60]:
        pr = g["producer"]
        print(f"  {g['id'][:48]:48s} {g['kind']:9s} decl={str(pr['declared'])[:40]!s:40s} cand={[c.split('/')[-1] for c in pr['inferred_candidates'][:2]]} meta={g['metadata_files'][:2]} rul={len(g['authority']['rulings_naming_it'])}")
# production gens grade
print("\nPRODUCTION:")
for g in G:
    if g["status"].startswith("PRODUCTION"):
        print(f"  {g['grade']} {g['id']}  prod={g['producer']['script']}  auth={str(g['authority']['declared'])[:50]}")
