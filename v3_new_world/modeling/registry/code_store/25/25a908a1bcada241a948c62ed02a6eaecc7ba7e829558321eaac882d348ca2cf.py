"""agent C: bit-exact comparison of two runs' arrays (np.array_equal per key). python npz_compare.py <a.npz|a.npy> <b> <out.json>"""
import json
import sys
from pathlib import Path

import numpy as np

a_, b_ = Path(sys.argv[1]), Path(sys.argv[2])
if a_.suffix == ".npy":
    A, B = {"array": np.load(a_)}, {"array": np.load(b_)}
else:
    A, B = np.load(a_), np.load(b_)
ka = sorted(A.files if hasattr(A, "files") else A); kb = sorted(B.files if hasattr(B, "files") else B)
rep = dict(a=str(a_), b=str(b_), per_key={})
for k in sorted(set(ka) | set(kb)):
    if k not in ka or k not in kb:
        rep["per_key"][k] = False
        continue
    x, y = A[k], B[k]
    rep["per_key"][k] = bool(x.shape == y.shape and x.dtype == y.dtype and np.array_equal(x, y))
rep["all_equal"] = all(rep["per_key"].values())
Path(sys.argv[3]).write_text(json.dumps(rep, indent=1), encoding="utf-8")
print(json.dumps(rep["per_key"]), "ALL_EQUAL", rep["all_equal"])
