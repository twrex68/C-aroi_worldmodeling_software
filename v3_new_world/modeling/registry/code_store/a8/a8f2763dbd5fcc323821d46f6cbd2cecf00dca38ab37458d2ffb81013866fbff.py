"""agent_D: compare two Stage D window runs (arrays bit-exact, report keys, pass rows, gates)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
a_, b_ = (HERE / "runs" / n for n in sys.argv[1:3])
print("==", a_.name, "vs", b_.name)
for f in ("lp_lem.npy", "lp_lem_raw.npy", "lp_lem_start.npy", "lp_lem_domain.npy"):
    A = np.load(a_ / f); B = np.load(b_ / f)
    same = A.shape == B.shape and np.array_equal(A, B)
    extra = ""
    if not same and A.shape == B.shape:
        dif = A != B
        extra = f"differing {int(dif.sum())} cells, max |d| {float(np.abs(A.astype(np.float64) - B.astype(np.float64)).max()):.2f}"
    print(f"  {f}: bit-exact={same} {extra}")
for f in ("pass_frame_v19.npz",):
    A = np.load(a_ / f); B = np.load(b_ / f)
    print(f"  {f}:", {k: bool(np.array_equal(A[k], B[k])) for k in A.files})
ra = (a_ / "pass_routes_v19.json").read_text(encoding="utf-8"); rb = (b_ / "pass_routes_v19.json").read_text(encoding="utf-8")
print("  pass_routes_v19.json identical:", ra == rb)
RA = json.load(open(a_ / "report.json", encoding="utf-8")); RB = json.load(open(b_ / "report.json", encoding="utf-8"))
skip = {"producer", "generation", "date", "tag", "seconds", "tile_ledger", "parallel_v11"}
kd = sorted(set(RA) ^ set(RB))
diff_keys = [k for k in RA if k in RB and k not in skip and json.dumps(RA[k], sort_keys=True) != json.dumps(RB[k], sort_keys=True)]
print("  report keys only in one:", kd, "| differing (ex. run metadata):", diff_keys)
led_a = [{k: v for k, v in t.items() if k not in ("seconds", "warm_step", "pid")} for t in RA["tile_ledger"]]
led_b = [{k: v for k, v in t.items() if k not in ("seconds", "warm_step", "pid")} for t in RB["tile_ledger"]]
print("  tile ledger (ex. timing) identical:", led_a == led_b)
print("  gates A:", RA["gates"])
print("  gates B:", RB["gates"])
for R, nm in ((RA, a_.name), (RB, b_.name)):
    for c in R["pass_saddles_v19"]["complexes"]:
        if c["skip"]:
            continue
        rt = c.get("route") or {}
        print(f"  {nm} complex {c['id']} bbox {c['bbox']}: ok={c.get('ok')} route={'yes' if c.get('route') else 'none'} max_grade={rt.get('max_grade')} "
              f"counter={rt.get('counter_climb_m')} usable={c.get('usable_crest_share')} flat={c.get('flat_share')} bypass={c.get('bypass')}/{c.get('bypass_foot')} "
              f"bottleneck={c.get('bottleneck_m')} col={rt.get('max_m')} drop={rt.get('drop_to_sides_m')} len={rt.get('length_km')}")
