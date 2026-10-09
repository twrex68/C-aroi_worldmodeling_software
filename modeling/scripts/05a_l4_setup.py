"""L4 v12 stage A (656x1312): build the sparse linear system.
NOTE: resolution reduced from user's requested 1312x2625 to 656x1312 due to
VM compute constraints (2 CPU, 3.8GB, 3-min-per-call limit). This matches
the prior working L4 solution's ~40 km resolution. Upsampling to 2625x5250
happens in stage C for storage consistency with the rest of v12.
"""
import numpy as np, os, time, resource
from PIL import Image
import scipy.sparse as sp
from scipy import ndimage as ndi

t0 = time.time()
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"
OUT = f"{PIPE}/l4_intermediates"
os.makedirs(OUT, exist_ok=True)
def log(m): print(f"[{time.time()-t0:6.1f}s {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024:5.0f}MB] {m}", flush=True)

R_M = 6530.0 * 1.60934 * 1000; OMEGA = 2*np.pi/(28*3600); RHO_W = 1027.0
R_B = 4.3e-3; H_MIN = 100.0; H_MAX = 12000.0
R_EDDY = 2.0e-7  # Cëaroi-derived Munk lateral eddy dissipation (Laplacian, s⁻¹); U_eddy·L_R·k²_gyre scaling
R_CHAN = 0.0; COS_SAFE = 5e-3

log("loading inputs")
land_full = np.load(f"{DATA}/g9_land_v3fix9.npy")
elev_full = np.load(f"{DATA}/g9_elev_v3fix9.npy")
wind = np.load(f"{PIPE}/step2_l5_winds_v0.npz")
curl_full = wind["curl_tau_ann"].astype(np.float64)

# Downsample to L4 grid: 656x1312 (~40 km/cell, ~1/4 of atmospheric)
M_ROWS, M_COLS = 656, 1312
def down_box(arr, r, c):
    return np.asarray(Image.fromarray(arr.astype(np.float32), mode="F").resize((c, r), Image.BOX), dtype=np.float64)

land_frac = down_box(land_full.astype(np.float64), M_ROWS, M_COLS)
land = (land_frac > 0.5).astype(np.int8)
elev = down_box(elev_full, M_ROWS, M_COLS)
curl = down_box(curl_full, M_ROWS, M_COLS)
ocean = (land == 0)
H_safe = np.where(ocean, np.clip(-elev * 0.3048, H_MIN, H_MAX), H_MAX)  # avoid /0
H = np.where(ocean, np.clip(-elev * 0.3048, H_MIN, H_MAX), 0.0)
log(f"grid {M_ROWS}x{M_COLS}, ocean frac {ocean.mean():.3f}, H median {np.median(H[ocean]):.0f} m")

LAT = np.linspace(90 - 90/M_ROWS, -90 + 90/M_ROWS, M_ROWS)
phi = np.deg2rad(LAT)
DLAM = np.deg2rad(360.0/M_COLS); DPHI = np.deg2rad(180.0/M_ROWS)
cosp = np.cos(phi); tanp = np.tan(phi); beta = 2*OMEGA*cosp/R_M
safe_row = np.abs(cosp) > COS_SAFE
solvable = ocean & safe_row[:, None]

r_field = R_B / H_safe + R_EDDY  # bottom drag + Munk eddy dissipation
row_land_frac = land.mean(axis=1)
south_open_rows = np.where((LAT < -35) & (LAT > -70) & (row_land_frac < 0.03))[0]
if len(south_open_rows) > 0:
    r_field[south_open_rows] += R_CHAN
log(f"unblocked SH band: {len(south_open_rows)} rows")

labels, nlab = ndi.label(land > 0)
parent = np.arange(nlab + 1)
def find(x):
    while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
    return x
for i in range(M_ROWS):
    l = labels[i, 0]; r = labels[i, -1]
    if l and r:
        ra, rb = find(l), find(r)
        if ra != rb: parent[ra] = rb
rep = np.array([find(k) for k in range(nlab + 1)])
final_lbl = rep[labels]
uniq = np.unique(final_lbl); uniq = uniq[uniq > 0]
log(f"land components: {len(uniq)}")

idx = -np.ones((M_ROWS, M_COLS), dtype=np.int64)
sf = solvable.ravel(order="C")
idx.ravel(order="C")[sf] = np.arange(int(sf.sum()))
n_unknown = int(sf.sum())
log(f"unknowns: {n_unknown:,}")

log("assembling matrix")
ii, jj = np.where(solvable)
row_idx = idx[ii, jj]
r_here = r_field[ii, jj]
a_lam = r_here / (R_M**2 * cosp[ii]**2 * DLAM**2)
a_phi = r_here / (R_M**2 * DPHI**2)
tan_term = r_here / (R_M**2) * tanp[ii] / (2*DPHI)
beta_c = beta[ii] / (R_M * cosp[ii] * 2*DLAM)
diag = -2*a_lam - 2*a_phi
ce = a_lam + beta_c; cw = a_lam - beta_c
cn = a_phi - tan_term; cs = a_phi + tan_term

def contrib(di, dj, coef, wrap):
    ni = ii + di
    nj = (jj + dj) % M_COLS if wrap else jj + dj
    if wrap:
        ok = np.ones_like(ni, dtype=bool)
    else:
        ok = (ni >= 0) & (ni < M_ROWS)
    sel = np.where(ok)[0]
    ns_i = ni[sel]; ns_j = nj[sel]
    inside = solvable[ns_i, ns_j]
    sel2 = sel[inside]
    return row_idx[sel2], idx[ns_i[inside], ns_j[inside]], coef[sel2]

re_, ce_, de_ = contrib(0,  1, ce, True)
rw_, cw_, dw_ = contrib(0, -1, cw, True)
rn_, cn_, dn_ = contrib(-1, 0, cn, False)
rs_, cs_, ds_ = contrib(1,  0, cs, False)

rows_all = np.concatenate([row_idx, re_, rw_, rn_, rs_])
cols_all = np.concatenate([row_idx, ce_, cw_, cn_, cs_])
data_all = np.concatenate([diag, de_, dw_, dn_, ds_])
A = sp.coo_matrix((data_all, (rows_all, cols_all)), shape=(n_unknown, n_unknown)).tocsr()
b = curl[ii, jj] / RHO_W
log(f"A: {A.shape}, nnz={A.nnz}, coef range [{np.abs(data_all).min():.3e}, {np.abs(data_all).max():.3e}]")

d_diag = np.abs(A.diagonal()); d_diag[d_diag == 0] = 1.0
S_vec = 1.0/np.sqrt(d_diag)
A_eq = (sp.diags(S_vec) @ A @ sp.diags(S_vec)).tocsr()
b_eq = S_vec * b

sp.save_npz(f"{OUT}/setup_A_eq.npz", A_eq)
sp.save_npz(f"{OUT}/setup_A_raw.npz", A)
np.savez_compressed(f"{OUT}/setup_state.npz",
    b_eq=b_eq, S_vec=S_vec, b_raw=b,
    ii=ii.astype(np.int32), jj=jj.astype(np.int32), idx=idx.astype(np.int32),
    land=land, ocean=ocean, H=H, r_field=r_field, curl=curl,
    LAT=LAT, safe_row=safe_row, south_open_rows=south_open_rows,
    labels=final_lbl.astype(np.int32),
    consts=np.array([R_M, OMEGA, RHO_W, R_B, H_MIN, H_MAX, R_CHAN, DLAM, DPHI]),
    grid_shape=np.array([M_ROWS, M_COLS]))
log(f"saved setup (matrix {os.path.getsize(f'{OUT}/setup_A_eq.npz')/1e6:.1f} MB, state {os.path.getsize(f'{OUT}/setup_state.npz')/1e6:.1f} MB)")
log(f"TOTAL stage A: {time.time()-t0:.1f}s")
print("=== STAGE A DONE ===")
