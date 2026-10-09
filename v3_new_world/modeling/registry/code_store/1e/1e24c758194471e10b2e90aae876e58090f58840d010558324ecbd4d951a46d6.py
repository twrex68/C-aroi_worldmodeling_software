"""Null regression for c1_l5_winds_v8 --legacy against a c1_l5_winds_v7 generation (R82-5; the standing
rule: a new code path must reproduce its predecessor bit-for-bit with the new options off).
    python c1_l5_winds_v8_null_check_v1.py <v7 generation dir> <v8 --legacy generation dir>
Prints per-array identity; exits non-zero on any mismatch.
"""
import sys
from pathlib import Path

import numpy as np

a, b = Path(sys.argv[1]), Path(sys.argv[2])
za = np.load(a / "l5_winds_v7.npz", allow_pickle=False)
zb = np.load(b / "l5_winds_v8.npz", allow_pickle=False)
ok = True
for k in za.files:
    if k not in zb.files:
        print(f"  {k}: MISSING in v8"); ok = False; continue
    same = np.array_equal(za[k], zb[k])
    ok &= same
    print(f"  {k:32s} {'identical' if same else 'DIFFERS max|d| %.3e' % float(np.abs(za[k].astype(float) - zb[k].astype(float)).max())}")
extra = [k for k in zb.files if k not in za.files]
print(f"v8-only keys (allowed): {extra}")
print("NULL_REGRESSION_OK" if ok else "NULL_REGRESSION_FAILED")
sys.exit(0 if ok else 1)
