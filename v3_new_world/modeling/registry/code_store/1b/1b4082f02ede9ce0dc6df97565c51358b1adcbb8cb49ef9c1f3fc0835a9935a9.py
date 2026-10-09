import sys
import numpy as np

A = np.load(sys.argv[1]); B = np.load(sys.argv[2])
print("same keys:", sorted(A.files) == sorted(B.files))
for k in A.files:
    a, b = A[k], B[k]
    if a.shape != b.shape:
        print(f"  {k:28s} SHAPE {a.shape} vs {b.shape}"); continue
    if a.dtype.kind in "fc":
        eq = np.array_equal(a, b, equal_nan=True)
        d = np.nanmax(np.abs(a.astype(float) - b.astype(float))) if a.size else 0.0
        print(f"  {k:28s} {str(a.dtype):8s} identical={eq}  max|d|={d:.3g}")
    else:
        print(f"  {k:28s} {str(a.dtype):8s} identical={np.array_equal(a, b)}")
