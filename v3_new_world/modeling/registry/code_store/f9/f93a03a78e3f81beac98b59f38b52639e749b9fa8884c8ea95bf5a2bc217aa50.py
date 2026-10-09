"""Step 3: L4 v0 -- Stommel gyre solve at full (1312x2625) resolution.

r*Laplacian(psi) + beta*d(psi)/dx = curl(tau)/rho_water

Fixes applied vs. the three prior attempts (see notes/L4_ATTEMPTS.md):

1. POLE-REGION COEFFICIENT BLOWUP. The spherical Laplacian's longitude term
   carries a 1/cos(phi)^2 factor that diverges near the poles on any lat/lon
   raster (a well-documented class of bug -- see the
   spherical-geometry-and-bathymetry-pitfalls skill). Left unguarded, this
   plausibly explains the reported "1e-15 to 1e9" coefficient spread that
   broke bicgstab: a handful of near-pole rows carry coefficients many
   orders of magnitude larger than the rest of the grid. Cells poleward of
   |cos(phi)| < COS_SAFE are excluded from the unknown set (psi=0), matching
   the safe-mask convention already used in the Sverdrup attempt.
2. EQUILIBRATION / NONDIMENSIONALIZATION. psi is solved in units of PSI0
   (~100 Sv) and the matrix is symmetrically diagonal-equilibrated
   (psi_i -> psi_i / sqrt(|A_ii|)) before the Krylov solve, collapsing
   whatever magnitude spread remains after (1).
3. GMRES instead of bicgstab. The Stommel operator is non-symmetric (the
   beta-advection term breaks symmetry) -- GMRES is the natural fit and
   doesn't share bicgstab's parameter-breakdown failure mode.

Resolution: 1312x2625 (half the atmospheric 2625x5250) -- the "full"
resolution the three prior attempts used. This is NOT the further-coarsened
656x1312 grid the postmortem's own fallback recommendation proposed; kept at
full res per explicit direction, since at 1312x2625 the ~25 km/cell spacing
still resolves the Stommel boundary-layer width (~110 km given r=1e-6 and
Cëaroi's beta) with room to spare, unlike the coarser grid.
"""
import numpy as np, os, time, sys, resource
from PIL import Image
import scipy.sparse as sp
from scipy.sparse.linalg import gmres, spilu, LinearOperator

t0 = time.time()
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
PIPE = f"{BASE}/reference/data-archive/v12/pipeline"
DATA = f"{BASE}/reference/data-archive/v12"

def log(msg):
    print(f"[{time.time()-t0:7.1f}s] {msg}", flush=True)

# ---- constants ----
R_MI = 6530.0
R_M = R_MI * 1.60934 * 1000
OMEGA = 2*np.pi/(28*3600)
RHO_W = 1025.0
R_FRICTION = 1e-6      # Rayleigh friction, unchanged from prior attempts (gives ~110 km boundary layer)
COS_SAFE = 5e-3        # same threshold as the Sverdrup attempt (~0.29 deg pole cap)
PSI0 = 1e8             # reference scale for nondimensionalizing psi, ~100 Sv

# ---- load full-res inputs ----
log("loading inputs")
land_full = np.load(f"{DATA}/g9_land_v3fix9.npy")
wind = np.load(f"{PIPE}/step2_l5_winds_v0.npz")
curl_full = wind["curl_tau_ann"].astype(np.float64)
N_ROWS_FULL, N_COLS_FULL = land_full.shape
assert curl_full.shape == land_full.shape, f"shape mismatch {curl_full.shape} vs {land_full.shape}"

# ---- downsample to L4 grid: half resolution each dim ----
M_ROWS, M_COLS = N_ROWS_FULL // 2, N_COLS_FULL // 2
log(f"downsampling {land_full.shape} -> ({M_ROWS},{M_COLS})")

def resample(arr, rows, cols):
    im = Image.fromarray(arr.astype(np.float32), mode="F")
    im2 = im.resize((cols, rows), resample=Image.BOX)
    return np.asarray(im2, dtype=np.float64)

land_frac = resample(land_full.astype(np.float64), M_ROWS, M_COLS)
land = (land_frac > 0.5).astype(np.int8)
curl = resample(curl_full, M_ROWS, M_COLS)
ocean = (land == 0)
log(f"ocean fraction at L4 res: {ocean.mean():.4f} (full-res was {(land_full==0).mean():.4f})")

# ---- grid geometry ----
LAT = np.linspace(90 - 90/M_ROWS, -90 + 90/M_ROWS, M_ROWS)
phi = np.deg2rad(LAT)
DLAM = np.deg2rad(360.0/M_COLS)
DPHI = np.deg2rad(180.0/M_ROWS)
cosp = np.cos(phi)
tanp = np.tan(phi)
beta = 2*OMEGA*cosp/R_M

safe_row = np.abs(cosp) > COS_SAFE
log(f"pole-safe rows: {safe_row.sum()}/{M_ROWS} (excluded {(~safe_row).sum()} rows within ~{np.degrees(np.arcsin(COS_SAFE)):.2f} deg of a pole)")

solvable = ocean & safe_row[:, None]
n_excluded_ocean = int((ocean & ~safe_row[:, None]).sum())
log(f"ocean cells excluded by pole-safe mask: {n_excluded_ocean} ({100*n_excluded_ocean/max(int(ocean.sum()),1):.4f}% of ocean) -- treated as psi=0 boundary")

# ---- unknown index map ----
idx = -np.ones((M_ROWS, M_COLS), dtype=np.int64)
flat_solvable = solvable.ravel(order="C")
idx.ravel(order="C")[flat_solvable] = np.arange(flat_solvable.sum())
n_unknown = int(flat_solvable.sum())
log(f"unknowns: {n_unknown}")

ii, jj = np.where(solvable)
row_idx = idx[ii, jj]  # == np.arange(n_unknown), same order as ii,jj

a_lam = R_FRICTION / (R_M**2 * cosp[ii]**2 * DLAM**2)
a_phi_c = R_FRICTION / (R_M**2 * DPHI**2)
diag = -2*a_lam - 2*a_phi_c

beta_term = beta[ii] / (R_M * cosp[ii] * 2*DLAM)
tan_term = (R_FRICTION / (R_M**2)) * tanp[ii] / (2*DPHI)

coef_east  = a_lam + beta_term
coef_west  = a_lam - beta_term
coef_north = a_phi_c - tan_term   # i-1, poleward
coef_south = a_phi_c + tan_term   # i+1, equatorward

def neighbor_contrib(di, dj, coef, wrap_lon):
    ni = ii + di
    nj = (jj + dj) % M_COLS if wrap_lon else jj + dj
    if wrap_lon:
        in_bounds = np.ones(ni.shape, dtype=bool)
    else:
        in_bounds = (ni >= 0) & (ni < M_ROWS)
    sel = np.where(in_bounds)[0]
    ni_s, nj_s = ni[sel], nj[sel]
    ok = solvable[ni_s, nj_s]
    sel2 = sel[ok]
    return row_idx[sel2], idx[ni_s[ok], nj_s[ok]], coef[sel2]

r_e, c_e, d_e = neighbor_contrib(0, 1, coef_east, True)
r_w, c_w, d_w = neighbor_contrib(0, -1, coef_west, True)
r_n, c_n, d_n = neighbor_contrib(-1, 0, coef_north, False)
r_s, c_s, d_s = neighbor_contrib(1, 0, coef_south, False)

rows = np.concatenate([row_idx, r_e, r_w, r_n, r_s])
cols = np.concatenate([row_idx, c_e, c_w, c_n, c_s])
data = np.concatenate([diag, d_e, d_w, d_n, d_s])

A = sp.coo_matrix((data, (rows, cols)), shape=(n_unknown, n_unknown)).tocsr()
b_raw = curl[ii, jj] / RHO_W
log(f"matrix assembled: nnz={A.nnz}, raw coefficient range [{np.abs(data).min():.3e}, {np.abs(data).max():.3e}]")

# ---- nondimensionalize + equilibrate ----
d_diag = np.abs(A.diagonal())
d_diag[d_diag == 0] = 1.0
S_vec = 1.0/np.sqrt(d_diag)
S = sp.diags(S_vec)
A_eq = (S @ A @ S).tocsc()
b_eq = S @ (b_raw / PSI0)
log(f"equilibrated diag range [{np.abs(A_eq.diagonal()).min():.3f}, {np.abs(A_eq.diagonal()).max():.3f}] "
    f"(should be ~1.0); off-diag range [{np.abs(A_eq.data[A_eq.data!=0]).min():.3e}, {np.abs(A_eq.data).max():.3e}]")

# ---- solve ----
resid_log = []
def cb(rk):
    resid_log.append(rk)
    if len(resid_log) % 10 == 0 or len(resid_log) < 5:
        log(f"  gmres iter {len(resid_log)}: rel resid {rk:.3e}")

RESTART = 30
solver_used = None
try:
    log("building ILU preconditioner (fill_factor=5, drop_tol=1e-4)")
    ilu = spilu(A_eq, drop_tol=1e-4, fill_factor=5)
    M = LinearOperator(A_eq.shape, ilu.solve)
    log("starting GMRES with ILU preconditioner")
    y, info = gmres(A_eq, b_eq, M=M, rtol=1e-6, atol=0, restart=RESTART, maxiter=300,
                     callback=cb, callback_type='pr_norm')
    solver_used = "gmres+ilu"
except MemoryError as e:
    log(f"ILU path hit MemoryError ({e}); falling back to unpreconditioned GMRES")
    resid_log.clear()
    y, info = gmres(A_eq, b_eq, rtol=1e-6, atol=0, restart=RESTART, maxiter=1000,
                     callback=cb, callback_type='pr_norm')
    solver_used = "gmres_plain"

log(f"solver={solver_used} info={info} (0=converged) iters={len(resid_log)} final_resid={resid_log[-1] if resid_log else float('nan'):.3e}")

x = S_vec * y            # x = S @ y
psi_solved = PSI0 * x    # redimensionalize
resid_true = np.linalg.norm(A @ psi_solved - b_raw) / max(np.linalg.norm(b_raw), 1e-30)
log(f"true residual ||A*psi - b||/||b|| = {resid_true:.3e}")

# ---- scatter back to 2D grid ----
psi = np.zeros((M_ROWS, M_COLS))
psi[ii, jj] = psi_solved
psi_peak_Sv = np.abs(psi).max()/1e6
log(f"psi peak: {psi_peak_Sv:.1f} Sv")
log(f"|psi| by band: N-mid(35-45N) {np.abs(psi[(LAT>35)&(LAT<45)]).max()/1e6:.1f} Sv, "
    f"tropical(|lat|<20) {np.abs(psi[np.abs(LAT)<20]).max()/1e6:.1f} Sv, "
    f"S-mid(35-45S) {np.abs(psi[(LAT<-35)&(LAT>-45)]).max()/1e6:.1f} Sv")

# ---- derive u, v ----
u = np.zeros_like(psi); v = np.zeros_like(psi)
u[1:-1] = (1.0/(R_M*2*DPHI)) * (psi[2:] - psi[:-2])
psi_east = np.roll(psi, -1, axis=1); psi_west = np.roll(psi, 1, axis=1)
cosp_2D = np.broadcast_to(cosp[:, None], (M_ROWS, M_COLS))
v = np.where(safe_row[:, None], (psi_east - psi_west)/(R_M*cosp_2D*2*DLAM), 0)
umag = np.sqrt(u**2 + v**2); umag[~ocean] = 0
log(f"|u_current| peak: {umag.max():.3f} m/s, ocean-mean: {umag[ocean].mean():.4f} m/s, "
    f"ocean-median: {np.median(umag[ocean]):.4f} m/s")

peak_rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
log(f"peak RSS: {peak_rss_mb:.0f} MB")

meta = (f"L4 Stommel v0 (full-res, fixed): grid {M_ROWS}x{M_COLS}, solver={solver_used}, "
        f"gmres_info={info}, true_resid={resid_true:.3e}, psi_peak_Sv={psi_peak_Sv:.1f}, "
        f"u_peak_ms={umag.max():.3f}, pole_excluded_ocean_cells={n_excluded_ocean}, "
        f"n_unknown={n_unknown}, peak_rss_mb={peak_rss_mb:.0f}")

out_path = f"{PIPE}/step3_l4_currents_v1.npz"
np.savez_compressed(out_path,
    psi=psi.astype(np.float32), u=u.astype(np.float32), v=v.astype(np.float32),
    land=land.astype(np.int8),
    solver=np.array([solver_used]),
    _meta=np.array([meta]))
log(f"saved {out_path} ({os.path.getsize(out_path)/1e6:.1f} MB)")
log(f"TOTAL WALL TIME {time.time()-t0:.1f}s")
print("=== DONE ===", flush=True)
