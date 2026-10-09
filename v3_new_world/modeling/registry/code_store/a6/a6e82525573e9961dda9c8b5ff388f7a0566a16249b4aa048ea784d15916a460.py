"""agent C: the NULL-PATH test of Stage C v16 -- every array of the v16 run without --regions against chain P2's field
rf1/uplift_field_20260926_v4_ela_tarem (np.array_equal per key, dtype and shape), plus a sha256 per array.

    python null_compare.py <v16 null out dir> <out json>
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
slug = "ela_tarem"
new = np.load(Path(sys.argv[1]) / f"{slug}_uplift_field.npz")
ref = np.load(RF / "uplift_field_20260926_v4_ela_tarem" / f"{slug}_uplift_field.npz")
rep = dict(reference=str(RF / "uplift_field_20260926_v4_ela_tarem" / f"{slug}_uplift_field.npz"), candidate=str(Path(sys.argv[1]) / f"{slug}_uplift_field.npz"),
           keys_reference=sorted(ref.files), keys_candidate=sorted(new.files), per_key={})
for k in sorted(set(ref.files) | set(new.files)):
    if k not in ref.files or k not in new.files:
        rep["per_key"][k] = dict(equal=False, reason="missing in " + ("reference" if k not in ref.files else "candidate"))
        continue
    a, b = ref[k], new[k]
    eq = bool(a.shape == b.shape and a.dtype == b.dtype and np.array_equal(a, b))
    d = dict(equal=eq, dtype=str(a.dtype), shape=list(a.shape), sha256_ref=hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()[:16],
             sha256_new=hashlib.sha256(np.ascontiguousarray(b).tobytes()).hexdigest()[:16])
    if not eq and a.shape == b.shape and a.dtype.kind in "fiu":
        dd = np.abs(a.astype(np.float64) - b.astype(np.float64))
        d.update(n_diff=int((dd > 0).sum()), max_abs_diff=float(np.nanmax(dd)))
    rep["per_key"][k] = d
rep["all_equal"] = all(v["equal"] for v in rep["per_key"].values())
Path(sys.argv[2]).write_text(json.dumps(rep, indent=1), encoding="utf-8")
print(json.dumps({k: v["equal"] for k, v in rep["per_key"].items()}), "ALL_EQUAL", rep["all_equal"])
