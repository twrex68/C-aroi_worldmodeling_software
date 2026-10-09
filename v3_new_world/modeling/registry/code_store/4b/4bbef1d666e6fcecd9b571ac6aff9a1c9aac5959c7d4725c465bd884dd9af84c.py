"""agent_H: bit-exact comparison of two driver outputs (the arrays byte-for-byte, the pass npz, the report minus the
timing / identity keys and the v32 block). python bitexact.py RUN_A RUN_B [OUT.json]"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

AG = Path(__file__).resolve().parent
SKIP = {"producer", "generation", "date", "tag", "seconds", "tile_ledger", "parallel_v11", "hill_headroom_v32"}


def strip(d):
    if isinstance(d, dict):
        return {k: strip(v) for k, v in d.items() if k not in ("seconds", "warm_step", "pid", "elapsed")}
    if isinstance(d, list):
        return [strip(v) for v in d]
    return d


def main():
    a, b = AG / "runs" / sys.argv[1], AG / "runs" / sys.argv[2]
    res = dict(a=sys.argv[1], b=sys.argv[2], arrays={}, npz={}, report={})
    for f in sorted(p.name for p in a.glob("*.npy")):
        x, y = np.load(a / f), np.load(b / f)
        res["arrays"][f] = dict(equal=bool(x.shape == y.shape and x.dtype == y.dtype and x.tobytes() == y.tobytes()),
                                sha_a=hashlib.sha256(x.tobytes()).hexdigest()[:16], sha_b=hashlib.sha256(y.tobytes()).hexdigest()[:16],
                                max_abs=float(np.abs(x.astype(np.float64) - y.astype(np.float64)).max()) if x.shape == y.shape else None)
    for f in sorted(p.name for p in a.glob("*.npz")):
        x, y = np.load(a / f), np.load(b / f)
        res["npz"][f] = all(np.array_equal(x[k], y[k]) for k in x.files) and set(x.files) == set(y.files)
    ra = json.loads((a / "report.json").read_text(encoding="utf-8")); rb = json.loads((b / "report.json").read_text(encoding="utf-8"))
    keys = sorted((set(ra) | set(rb)) - SKIP)
    diff = [k for k in keys if strip(ra.get(k)) != strip(rb.get(k))]
    res["report"] = dict(keys_compared=len(keys), differing=diff, only_a=sorted(set(ra) - set(rb)), only_b=sorted(set(rb) - set(ra)))
    la = [(t["tile"], t["sig"], t["steps"]) for t in ra.get("tile_ledger", [])]; lb = [(t["tile"], t["sig"], t["steps"]) for t in rb.get("tile_ledger", [])]
    res["tile_ledger_equal_sig_steps"] = la == lb
    res["verdict"] = "ALL_BIT_EXACT" if all(v["equal"] for v in res["arrays"].values()) and all(res["npz"].values()) and not diff else "DIFFERS"
    print(json.dumps(res, indent=1))
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
