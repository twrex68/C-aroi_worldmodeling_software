import json, sys
slug, tag = sys.argv[1], sys.argv[2]
rep = json.load(open(f"intermediates/rf1/mountain_lem_{tag}_{slug}/report.json", encoding="utf-8"))
lp = rep["lone_prominence_v19"]
print("keys:", list(lp.keys()))
for k in lp:
    if k not in ("constants", "acted", "rows", "list"):
        print(" ", k, ":", json.dumps(lp[k], default=str)[:600])
rows = lp.get("rows") or lp.get("list") or lp.get("acted") or []
print("rows:", len(rows))
for r in rows:
    if r.get("px", 0) >= 5 and (r.get("shape_ok_dom") is False or r.get("shape_ok") is False or r.get("prom_ok") is False):
        print("FAIL:", json.dumps({k: r[k] for k in r if k not in ("rule",)}, default=str)[:900])
        print("   rule:", json.dumps(r.get("rule"), default=str)[:700])
print("speck findings:", json.dumps(rep.get("speck_shape_findings"), default=str)[:600])
print("held_depressions:", json.dumps(rep.get("held_depressions"), default=str)[:400])
