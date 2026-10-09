"""agent_G2: bit-exact comparison of two Stage D outputs: every .npy / .npz array (np.array_equal, dtype, shape) and the
report (every key except the run-identity / timing keys; the v31 report block listed separately).
    python cmp_runs.py <dirA> <dirB> [slug]"""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np

A, B = Path(sys.argv[1]), Path(sys.argv[2])
slug = sys.argv[3] if len(sys.argv) > 3 else "kal_torith"
IGN = {"producer", "generation", "date", "tag", "seconds", "tile_ledger", "parallel_v11", "small_cell_case_v31"}
ok = True
res = {}
for f in sorted(set(p.name for p in A.glob("*.np[yz]")) | set(p.name for p in B.glob("*.np[yz]"))):
    pa, pb = A / f, B / f
    if not pa.exists() or not pb.exists():
        res[f] = "MISSING in " + ("A" if not pa.exists() else "B"); ok = False; continue
    if f.endswith(".npy"):
        a, b = np.load(pa), np.load(pb)
        eq = a.dtype == b.dtype and a.shape == b.shape and bool(np.array_equal(a, b))
        res[f] = dict(equal=eq, dtype=str(a.dtype), shape=list(a.shape), sha_a=hashlib.sha256(a.tobytes()).hexdigest()[:16], sha_b=hashlib.sha256(b.tobytes()).hexdigest()[:16])
        if not eq and a.shape == b.shape:
            d = np.abs(a.astype(np.float64) - b.astype(np.float64))
            res[f].update(n_diff=int((d > 0).sum()), max_abs=float(d.max()))
    else:
        a, b = np.load(pa), np.load(pb)
        eq = sorted(a.files) == sorted(b.files) and all(np.array_equal(a[k], b[k]) for k in a.files)
        res[f] = dict(equal=bool(eq))
    ok &= res[f]["equal"] if isinstance(res[f], dict) else False
ra = json.loads((A / "report.json").read_text(encoding="utf-8")); rb = json.loads((B / "report.json").read_text(encoding="utf-8"))
diff = [k for k in sorted(set(ra) | set(rb)) if k not in IGN and ra.get(k) != rb.get(k)]
res["report_keys_differing"] = diff
res["report_v31_block"] = ("A" if "small_cell_case_v31" in ra else "") + ("B" if "small_cell_case_v31" in rb else "")
ok &= not diff
res["ALL_BIT_EXACT"] = bool(ok)
print(json.dumps(res, indent=1))
