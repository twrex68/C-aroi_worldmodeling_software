"""Null regression between two wind generations (any versions): every array in A must be present and
bit-identical in B (B may carry extra keys). R82-5 / the standing null-regression rule.
    python c1_l5_winds_null_check_v2.py <dir A> <npz name A> <dir B> <npz name B>
e.g.  ... l5_winds_20260922_v7_p2c l5_winds_v7.npz l5_winds_20260924_v9_null7_p2c l5_winds_v9.npz
Exits non-zero on any mismatch.
"""
import sys
from pathlib import Path

import numpy as np

da, fa, db, fb = sys.argv[1:5]
za = np.load(Path(da) / fa, allow_pickle=False)
zb = np.load(Path(db) / fb, allow_pickle=False)
ok = True
for k in za.files:
    if k not in zb.files:
        print(f"  {k}: MISSING in B"); ok = False; continue
    same = np.array_equal(za[k], zb[k])
    ok &= same
    if same:
        print(f"  {k:32s} identical")
    else:
        d = np.abs(za[k].astype(float) - zb[k].astype(float))
        print(f"  {k:32s} DIFFERS max|d| {float(d.max()):.3e}  mean|d| {float(d.mean()):.3e}")
print(f"B-only keys (allowed): {[k for k in zb.files if k not in za.files]}")
print("NULL_REGRESSION_OK" if ok else "NULL_REGRESSION_FAILED")
sys.exit(0 if ok else 1)
