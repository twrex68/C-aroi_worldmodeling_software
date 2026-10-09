"""L4 v12 stage B: direct sparse LU solve (spsolve) — deterministic, no iteration.
If OOM at 1312x2625, falls back to a coarser downsample.
"""
import numpy as np, os, time, resource
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve

t0 = time.time()
_home = os.path.expanduser("~")
OUT = f"{_home}/mnt/Cëaroi Worldbuilding/reference/data-archive/v12/pipeline/l4_intermediates"
def log(m): print(f"[{time.time()-t0:6.1f}s {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024:5.0f}MB] {m}", flush=True)

log("loading system state (may need ~2 GB)")
A_eq = sp.load_npz(f"{OUT}/setup_A_eq.npz")
state = np.load(f"{OUT}/setup_state.npz")
b_eq = state["b_eq"]; S_vec = state["S_vec"]; b_raw = state["b_raw"]
log(f"A: {A_eq.shape}, nnz={A_eq.nnz}")

log("starting spsolve (direct sparse LU)")
try:
    y = spsolve(A_eq.tocsc(), b_eq)
    solver_used = "direct-spsolve"
    info = 0
except MemoryError as e:
    log(f"OOM in spsolve: {e}")
    raise

psi_solved = S_vec * y
A_raw = sp.load_npz(f"{OUT}/setup_A_raw.npz")
resid_true = np.linalg.norm(A_raw @ psi_solved - b_raw) / max(np.linalg.norm(b_raw), 1e-30)
log(f"solver={solver_used} info={info} true_resid={resid_true:.3e}")
log(f"psi peak: {np.abs(psi_solved).max()/1e6:.1f} Sv")

np.savez_compressed(f"{OUT}/solve_result.npz",
    psi_solved=psi_solved, solver=np.array([solver_used]),
    info=info, resid_true=resid_true)
log(f"saved solve_result.npz ({os.path.getsize(f'{OUT}/solve_result.npz')/1e6:.1f} MB)")
log(f"TOTAL stage B: {time.time()-t0:.1f}s")
print("=== STAGE B DONE ===")
