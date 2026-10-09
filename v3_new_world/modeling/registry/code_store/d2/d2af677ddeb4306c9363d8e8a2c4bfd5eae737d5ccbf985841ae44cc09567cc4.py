"""agent_H2: does the driver's _grow resume from a partial checkpoint on this host? (read-only on the driver: imported; a
64 x 64 synthetic tile in dev/; the chunking forced by setting the module's CHUNK_MIN_CELLS to 0 in this process only)
  A: a fresh run of 10 steps in chunks of 5 (a partial written at step 5, removed at the end);
  B: the same run resumed from a partial written at step 5 (the state A had at step 5, the same signature).
python test_partial.py DRIVER_MODULE"""
import sys
import traceback
from pathlib import Path

import numpy as np

AG = Path(__file__).resolve().parent
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS))
import importlib  # noqa: E402

D = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else "l3_mountain_lem_v32")
D.CHUNK_MIN_CELLS = 0
D.CHUNK_STEPS = 5
H = W = 64
rng = np.random.default_rng(1)
z0 = (500.0 + 50.0 * rng.random((H, W))).astype(np.float32)
lat = np.full((H, W), 45.0)
g = D.E5.geom_from_affine(np.eye(2), 0.6, 0.6 / np.cos(np.radians(45.0)), lat)
prot = np.zeros((H, W), np.uint8)
outl = np.zeros((H, W), bool); outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
K = np.full((H, W), 1.25e-3 * 1e-2); Dd = np.full((H, W), 0.3); U = np.full((H, W), 6e-4); acc = np.full((H, W), 1.0)
track = np.ones((H, W), bool)
dev = AG / "dev"; dev.mkdir(exist_ok=True)
part = dev / "tp_part.npz"
for p in dev.glob("tp_part*"):
    p.unlink()
zA, rA = D._grow(z0, g, prot, outl, K, Dd, U, acc, track, part, "SIG", 10, 1e5, no_stop=True)
print("A fresh: done", rA["lem"], "partial left:", part.exists())
z5, r5 = D._grow(z0, g, prot, outl, K, Dd, U, acc, track, dev / "tp5_part.npz", "SIG", 5, 1e5, no_stop=True)
D._savez_atomic(part, z=z5, done=5, hist=np.zeros(5), sig="SIG")
try:
    zB, rB = D._grow(z0, g, prot, outl, K, Dd, U, acc, track, part, "SIG", 10, 1e5, no_stop=True)
    print("B resumed: done", rB["lem"], "== A:", bool(np.array_equal(zA, zB)), "partial left:", part.exists())
except Exception as e:  # noqa: BLE001
    print("B resumed: FAILED", type(e).__name__, str(e)[:200])
    traceback.print_exc(limit=2)
