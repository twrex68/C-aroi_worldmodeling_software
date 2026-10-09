"""Print the v31 small-cell-case block of a sheet's Stage D report. usage: python v31_block.py <slug> <tag>"""
import json, sys
slug, tag = sys.argv[1], sys.argv[2]
rep = json.load(open(f"intermediates/rf1/mountain_lem_{tag}_{slug}/report.json", encoding="utf-8"))
b = rep.get("small_cell_case_v31")
if not b:
    print("no small_cell_case_v31 block"); sys.exit()
print("keys:", list(b.keys()))
for k in b:
    if k in ("part1", "part2", "sc_hrep", "part3", "tiles"):
        continue
    print(" ", k, ":", json.dumps(b[k], default=str)[:400])
p1 = b.get("part1") or {}
print("\n== part1 keys:", list(p1.keys()) if isinstance(p1, dict) else type(p1))
comps = p1.get("components") or p1.get("comps") or (p1 if isinstance(p1, list) else [])
if isinstance(p1, dict):
    for k in p1:
        if k not in ("components", "comps"):
            print("  ", k, ":", json.dumps(p1[k], default=str)[:400])
if comps:
    print("  case components:", len(comps))
    keys = list(comps[0].keys()); print("  row keys:", keys)
    big = sorted(comps, key=lambda c: -c.get("px", 0))[:6]
    for c in big:
        print("   ", json.dumps(c, default=str)[:300])
p2 = b.get("part2") or b.get("sc_hrep") or {}
print("\n== part2:", json.dumps(p2, default=str)[:1500])
p3 = b.get("part3")
if p3:
    print("\n== part3:", json.dumps(p3, default=str)[:500])
t = b.get("tiles")
if t:
    print("\n== tiles:", json.dumps(t, default=str)[:400])
