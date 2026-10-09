"""agent_G: the v28 null check -- v28 flag off against v27 on the same window, from fresh work folders: every array
bit-exact and the report equal apart from the run-identity fields (producer, generation, tag, seconds, per-tile timing/pid/sig)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOLATILE = {"producer", "generation", "tag", "seconds", "date"}
TILE_VOLATILE = {"seconds", "warm_step", "pid"}


def strip(r):
    r = {k: v for k, v in r.items() if k not in VOLATILE}
    r["tile_ledger"] = [{k: v for k, v in t.items() if k not in TILE_VOLATILE} for t in r["tile_ledger"]]
    r["parallel_v11"] = {k: v for k, v in r["parallel_v11"].items() if k != "pool_breaks"}
    return r


res = {}
for a_, b_ in [p.split(":") for p in sys.argv[1:]]:
    A, B = HERE / "runs" / a_, HERE / "runs" / b_
    arr = {}
    for f in sorted(A.glob("*.npy")):
        x = np.load(f); y = np.load(B / f.name)
        arr[f.name] = bool(x.shape == y.shape and x.dtype == y.dtype and np.array_equal(x, y))
    ra = strip(json.loads((A / "report.json").read_text(encoding="utf-8")))
    rb = strip(json.loads((B / "report.json").read_text(encoding="utf-8")))
    diff_keys = sorted(k for k in set(ra) | set(rb) if ra.get(k) != rb.get(k))
    sig_same = all(ta["sig"] == tb["sig"] for ta, tb in zip(ra["tile_ledger"], rb["tile_ledger"]))
    res[f"{a_} vs {b_}"] = dict(arrays_bit_exact=arr, all_arrays=all(arr.values()), report_diff_keys=diff_keys, tile_sig_equal=sig_same)
print(json.dumps(res, indent=1))
(HERE / "null_check.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
