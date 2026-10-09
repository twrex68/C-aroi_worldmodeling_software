"""agent_E scratch: bit-exact comparison of two Stage D runs (every saved array; the report minus its metadata, the tile
ledger's timing fields and the v25 report block).
    python compare.py <run A> <run B>"""
import json
import sys
from pathlib import Path

import numpy as np

RUNS = Path(__file__).resolve().parent / __import__("os").environ.get("CMP_RUNS", "runs")
A, B = RUNS / sys.argv[1], RUNS / sys.argv[2]
ok = True
for f in sorted(p.name for p in A.iterdir() if p.suffix in (".npy", ".npz")):
    if f.endswith(".npz"):
        da, db = np.load(A / f), np.load(B / f)
        same = sorted(da.files) == sorted(db.files) and all(np.array_equal(da[k], db[k]) for k in da.files)
    else:
        same = np.array_equal(np.load(A / f), np.load(B / f))
    ok &= same
    print(f"{f}: {'identical' if same else 'DIFFERENT'}")
ra = json.loads((A / "report.json").read_text(encoding="utf-8")); rb = json.loads((B / "report.json").read_text(encoding="utf-8"))
META = {"producer", "generation", "date", "tag", "seconds", "tile_ledger", "region_kinds_v25", "parallel_v11"}
diff = [k for k in sorted(set(ra) | set(rb)) if k not in META and ra.get(k) != rb.get(k)]
print("report keys differing (metadata aside):", diff or "none")
la = [{k: v for k, v in t.items() if k not in ("seconds", "warm_step", "pid")} for t in ra["tile_ledger"]]
lb = [{k: v for k, v in t.items() if k not in ("seconds", "warm_step", "pid")} for t in rb["tile_ledger"]]
print("tile ledgers (timing aside):", "identical" if la == lb else "DIFFERENT")
print("sig A == sig B:", [t["sig"] for t in ra["tile_ledger"]] == [t["sig"] for t in rb["tile_ledger"]])
print("BIT-EXACT" if ok and not diff and la == lb else "NOT BIT-EXACT")
