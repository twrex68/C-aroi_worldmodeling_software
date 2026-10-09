"""L4 v12 — Stommel barotropic gyre solve, AMG-preconditioned, on v3fix9 geography.

Physics recipe (per canon narrative + ocean skill):
  r(x,y)·∇²ψ + β·∂ψ/∂x = curl(τ)/ρ_water
where r(x,y) = R_b / H(x,y) is depth-dependent Rayleigh friction (strong on
shelves and slopes, weak in the abyss), consistent with the canon narrative's
"Friction is physical, not a fudge. Linear bottom drag r = R_b/H".

Boundary conditions: ψ = 0 on all landmasses (v0 island-rule treatment; per-
landmass ψ constants can be added later if needed. Given v3fix9's northern
continents block the boreal circumpolar current naturally, and the southern
open band is handled by explicit form-drag, the "one ψ=0" simplification is
adequate for a first pass and can be verified against the canon targets.)

Form drag in the unblocked Southern Ocean latitude band: an extra `r_chan`
term applied to cells inside the unblocked longitudinal band, to represent
topographic form stress the barotropic solver cannot generate on its own
(per the ocean skill's "circumpolar braking" section).

Solver: AMG (pyamg smoothed aggregation) as preconditioner for CG on the
symmetrised operator, or GMRES on the full non-symmetric operator. Falls
back cleanly to direct sparse LU if AMG setup fails.

Written to be run standalone on the user's device. All intermediates saved
to reference/data-archive/v12/pipeline/l4_intermediates/ for later audit.
"""
import numpy as np, os, time, sys, resource
from PIL import Image
import scipy.sparse as sp
from scipy.sparse.linalg import gmres, spsolve, LinearOperator
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm

t0 = time.time()

# ==== paths ====
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"
OUT = f"{PIPE}/l4_intermediates"
os.makedirs(OUT, exist_ok=True)

def log(m):
    dt = time.time() - t0
    mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
    print(f"[{dt:7.1f}s {mb:5.0f}MB] {m}", flush=True)

# ==== planetary constants (Cëaroi) ====
R_MI = 6530.0
R_M = R_MI * 1.60934 * 1000
OMEGA = 2*np.pi/(28*3600)      # 28-hour day
RHO_W = 1027.0                  # sea water density kg/m³
RHO_A = 1.42                    # Cëaroi air density (1.16× Earth)

# Friction: r(x,y) = R_b / H; R_b calibrated so basin-mean r matches ~1e-6 (Earth-typical)
# For H_mean ~ 4300 m, R_b = r * H ~ 4.3e-3
R_B = 4.3e-3                    # bottom-drag coefficient (m/s)
# floor for very shallow: cap r to prevent blowup on continental shelves (<100 m)
H_MIN = 100.0                   # meters
# ceiling for very deep: cap r floor
H_MAX = 12000.0                 # meters

# Form-drag brake in Southern Ocean unblocked band (calibrated to ~232 Sv ACC per canon)
# Applied as extra `r_chan` inside a latitude band defined empirically from land coverage
R_CHAN = 1.47e-6                # canon value from refresher

COS_SAFE = 5e-3                 # pole exclusion threshold (~0.29°)

# ==== load inputs ====
log("loading L3 topography + L5 winds")
land_full = np.load(f"{DATA}/g9_land_v3fix9.npy")     # 2625x5250 bool
elev_full = np.load(f"{DATA}/g9_elev_v3fix9.npy")     # 2625x5250 float32, ft
wind = np.load(f"{PIPE}/step2_l5_winds_v0.npz")
curl_full = wind["curl_tau_ann"].astype(np.float64)   # 2625x5250, wind-stress curl [N/m³]
tau_x = wind.get("tau_x_ann", None)
tau_y = wind.get("tau_y_ann", None)
if tau_x is not None: tau_x = tau_x.astype(np.float64)
if tau_y is not None: tau_y = tau_y.astype(np.float64)

N_FULL_ROWS, N_FULL_COLS = land_full.shape
log(f"L3: {N_FULL_ROWS}x{N_FULL_COLS}, elev range [{elev_full.min():.0f}, {elev_full.max():.0f}] ft")
log(f"L5 wind curl: shape {curl_full.shape}, range [{curl_full.min():.3e}, {curl_full.max():.3e}] N/m³")

# ==== downsample to L4 grid: half res each dim = 1312x2625 ====
M_ROWS, M_COLS = N_FULL_ROWS // 2, N_FULL_COLS // 2
log(f"downsampling to L4 grid {M_ROWS}x{M_COLS} (~25 km/cell)")

def resample_bilinear(arr, rows, cols):
    im = Image.fromarray(arr.astype(np.float32), mode="F")
    im2 = im.resize((cols, rows), resample=Image.BILINEAR)
    return np.asarray(im2, dtype=np.float64)

def resample_box(arr, rows, cols):
    im = Image.fromarray(arr.astype(np.float32), mode="F")
    im2 = im.resize((cols, rows), resample=Image.BOX)
    return np.asarray(im2, dtype=np.float64)

land_frac = resample_box(land_full.astype(np.float64), M_ROWS, M_COLS)
land = (land_frac > 0.5).astype(np.int8)
elev = resample_box(elev_full, M_ROWS, M_COLS)
curl = resample_box(curl_full, M_ROWS, M_COLS)
ocean = (land == 0)
log(f"ocean fraction at L4 res: {ocean.mean():.4f} (full-res: {(land_full==0).mean():.4f})")

# convert elev to depth in meters (H > 0 for ocean, cap at H_MAX)
H = np.where(ocean, np.clip(-elev * 0.3048, H_MIN, H_MAX), 0.0)
log(f"ocean depth H (m): min {H[ocean].min():.0f}, median {np.median(H[ocean]):.0f}, max {H[ocean].max():.0f}")

# ==== grid geometry ====
LAT = np.linspace(90 - 90/M_ROWS, -90 + 90/M_ROWS, M_ROWS)
LON = np.linspace(360/M_COLS/2, 360 - 360/M_COLS/2, M_COLS)
phi = np.deg2rad(LAT)
DLAM = np.deg2rad(360.0/M_COLS)
DPHI = np.deg2rad(180.0/M_ROWS)
cosp = np.cos(phi)
tanp = np.tan(phi)
beta = 2*OMEGA*cosp/R_M
safe_row = np.abs(cosp) > COS_SAFE
solvable = ocean & safe_row[:, None]
n_excluded_ocean = int((ocean & ~safe_row[:, None]).sum())
log(f"pole-safe rows: {safe_row.sum()}/{M_ROWS}; excluded ocean cells: {n_excluded_ocean}")

# ==== depth-dependent friction r(x,y) = R_B / H ====
# with the floor/ceiling above, r ranges from R_B/H_MAX to R_B/H_MIN
r_field = np.where(H > 0, R_B / H, R_B / H_MAX)
# The Southern Ocean form-drag brake:
# Identify unblocked longitudinal band. Definition: rows where land coverage < 3%
row_land_frac = land.mean(axis=1)
south_open_rows = np.where((LAT < -35) & (LAT > -70) & (row_land_frac < 0.03))[0]
south_open_lats = LAT[south_open_rows] if len(south_open_rows) > 0 else np.array([])
log(f"unblocked SH band: {len(south_open_rows)} rows spanning {south_open_lats.min() if len(south_open_lats)>0 else 'none'}–{south_open_lats.max() if len(south_open_lats)>0 else 'none'}° (land coverage <3%)")
# Apply form-drag brake in those rows: add r_chan to the base friction
if len(south_open_rows) > 0:
    r_field[south_open_rows] += R_CHAN

log(f"r_field range: [{r_field[ocean].min():.3e}, {r_field[ocean].max():.3e}] (mean {r_field[ocean].mean():.3e})")

# ==== audit 01: land components (island rule scoping) ====
log("audit 01: land components")
from scipy import ndimage as ndi
labels, nlab = ndi.label(land > 0)
# wrap-aware merge
parent = np.arange(nlab + 1)
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb: parent[ra] = rb
for i in range(M_ROWS):
    l = labels[i, 0]; r = labels[i, -1]
    if l and r: union(l, r)
rep = np.array([find(k) for k in range(nlab + 1)])
final_lbl = rep[labels]
uniq = np.unique(final_lbl); uniq = uniq[uniq > 0]
comp_area = {}
cosphi_2d = np.broadcast_to(cosp[:, None], land.shape)
total_w = float(cosphi_2d.sum())
sq_mi_per_unit = 536.2 / total_w
for u in uniq:
    m = (final_lbl == u)
    comp_area[u] = float(cosphi_2d[m].sum()) * sq_mi_per_unit
sorted_comp = sorted(comp_area.items(), key=lambda kv: -kv[1])
log(f"land components: {len(uniq)} total; top 15:")
for rank, (u, a) in enumerate(sorted_comp[:15], 1):
    log(f"  #{rank:2}: label={u} area={a:8.3f} M sq mi")
n_significant = sum(1 for _, a in sorted_comp if a >= 0.1)
log(f"  significant (>=0.1 M sq mi): {n_significant}")
np.save(f"{OUT}/audit_01_land_components.npy", final_lbl.astype(np.int32))

# render land components audit map
fig, ax = plt.subplots(figsize=(20, 10), dpi=100)
# assign each of top-13 a distinct color; rest a light color
top_labels = [u for u, _ in sorted_comp[:20]]
disp = np.zeros_like(final_lbl, dtype=np.float32)
for i, u in enumerate(top_labels, 1):
    disp[final_lbl == u] = i
disp[final_lbl == 0] = np.nan
cmap = plt.cm.tab20
ax.imshow(disp, aspect='auto', cmap=cmap, vmin=0.5, vmax=20.5, extent=[0, 360, -90, 90])
ax.set_title(f"Audit 01: land components (top 20 shown, {len(uniq)} total)")
ax.set_xlabel("lon"); ax.set_ylabel("lat")
plt.tight_layout()
plt.savefig(f"{OUT}/audit_01_land_components.png", dpi=100)
plt.close()
log(f"wrote audit_01_land_components.png (+ .npy)")

# ==== unknown index map (single-ψ boundary treatment for v0) ====
idx = -np.ones((M_ROWS, M_COLS), dtype=np.int64)
flat = solvable.ravel(order="C")
idx.ravel(order="C")[flat] = np.arange(flat.sum())
n_unknown = int(flat.sum())
log(f"unknowns: {n_unknown:,}")

# ==== matrix assembly on sphere ====
# For each ocean cell (i,j):
#   r_ij · [ ∂²ψ/∂x² + ∂²ψ/∂y² - (tanφ/R²)·∂ψ/∂φ ]  +  β_i · ∂ψ/∂x  =  curl_ij / ρ
# ∂²ψ/∂x² on sphere = (1/(R² cos²φ)) ∂²ψ/∂λ²
# ∂²ψ/∂y² on sphere = (1/R²) ∂²ψ/∂φ²
# ∂ψ/∂x on sphere = (1/(R cosφ)) ∂ψ/∂λ
log("assembling matrix")
ii, jj = np.where(solvable)
row_idx = idx[ii, jj]
r_here = r_field[ii, jj]

a_lam = r_here / (R_M**2 * cosp[ii]**2 * DLAM**2)
a_phi = r_here / (R_M**2 * DPHI**2)
tan_term_coef = r_here / (R_M**2) * tanp[ii] / (2*DPHI)
beta_coef = beta[ii] / (R_M * cosp[ii] * 2*DLAM)

diag = -2*a_lam - 2*a_phi
coef_east  = a_lam + beta_coef
coef_west  = a_lam - beta_coef
coef_north = a_phi - tan_term_coef   # i-1
coef_south = a_phi + tan_term_coef   # i+1

def contrib(di, dj, coef, wrap):
    ni = ii + di
    nj = (jj + dj) % M_COLS if wrap else jj + dj
    if wrap:
        in_bounds = np.ones_like(ni, dtype=bool)
    else:
        in_bounds = (ni >= 0) & (ni < M_ROWS)
    sel = np.where(in_bounds)[0]
    ni_s, nj_s = ni[sel], nj[sel]
    ok = solvable[ni_s, nj_s]
    sel2 = sel[ok]
    return row_idx[sel2], idx[ni_s[ok], nj_s[ok]], coef[sel2]

r_e, c_e, d_e = contrib(0,  1, coef_east,  True)
r_w, c_w, d_w = contrib(0, -1, coef_west,  True)
r_n, c_n, d_n = contrib(-1, 0, coef_north, False)
r_s, c_s, d_s = contrib(1,  0, coef_south, False)

rows_all = np.concatenate([row_idx, r_e, r_w, r_n, r_s])
cols_all = np.concatenate([row_idx, c_e, c_w, c_n, c_s])
data_all = np.concatenate([diag, d_e, d_w, d_n, d_s])

A = sp.coo_matrix((data_all, (rows_all, cols_all)), shape=(n_unknown, n_unknown)).tocsr()
b = curl[ii, jj] / RHO_W
log(f"A: {A.shape}, nnz={A.nnz}, coef range [{np.abs(data_all).min():.3e}, {np.abs(data_all).max():.3e}]")

# equilibration for AMG conditioning
d_diag = np.abs(A.diagonal())
d_diag[d_diag == 0] = 1.0
S_vec = 1.0/np.sqrt(d_diag)
S = sp.diags(S_vec)
A_eq = (S @ A @ S).tocsr()
b_eq = S @ b
log(f"equilibrated diag range [{np.abs(A_eq.diagonal()).min():.3f}, {np.abs(A_eq.diagonal()).max():.3f}]")

# ==== solve with AMG-preconditioned GMRES ====
try:
    import pyamg
    log("building AMG hierarchy (smoothed_aggregation_solver)")
    ml = pyamg.smoothed_aggregation_solver(A_eq.tocsr(), max_coarse=200, strength=('symmetric', {'theta': 0.05}))
    log(f"AMG hierarchy: {len(ml.levels)} levels, sizes {[lvl.A.shape[0] for lvl in ml.levels]}")
    M_prec = ml.aspreconditioner(cycle='V')
    resid = []
    def cb(rk):
        resid.append(rk)
        if len(resid) < 5 or len(resid) % 10 == 0:
            log(f"  gmres iter {len(resid)}: rel resid {rk:.3e}")
    log("starting AMG-preconditioned GMRES")
    y, info = gmres(A_eq, b_eq, M=M_prec, rtol=1e-7, atol=0, restart=50, maxiter=200,
                     callback=cb, callback_type='pr_norm')
    solver_used = "gmres+amg-sa"
except Exception as e:
    log(f"AMG path FAILED ({type(e).__name__}: {e}); falling back to direct spsolve")
    y = spsolve(A_eq.tocsc(), b_eq)
    info = 0
    solver_used = "direct-spsolve-fallback"

psi_solved = S_vec * y

# true residual for reporting
resid_true = np.linalg.norm(A @ psi_solved - b) / max(np.linalg.norm(b), 1e-30)
log(f"solver={solver_used} info={info} iters={len(resid) if 'resid' in dir() and resid else '-'} true_resid={resid_true:.3e}")

psi = np.zeros((M_ROWS, M_COLS))
psi[ii, jj] = psi_solved
psi_peak_Sv = np.abs(psi).max() / 1e6

# ==== velocities: u = ∂ψ/∂y / H  ,  v = -∂ψ/∂x / H  (barotropic transport / depth) ====
# Standard convention: ψ is depth-integrated transport; horizontal velocity = ∇×(ψ ẑ)/H
u = np.zeros_like(psi); v = np.zeros_like(psi)
u[1:-1] = -(1.0/(R_M*2*DPHI)) * (psi[2:] - psi[:-2])   # -∂ψ/∂y (poleward derivative)
psi_east = np.roll(psi, -1, axis=1); psi_west = np.roll(psi, 1, axis=1)
cosp_2D = np.broadcast_to(cosp[:, None], (M_ROWS, M_COLS))
v = np.where(safe_row[:, None], (psi_east - psi_west)/(R_M*cosp_2D*2*DLAM), 0)
# divide by depth to get true velocity (m/s)
H_safe = np.where(H > 0, H, 1.0)
u_true = np.where(ocean, u / H_safe, 0)
v_true = np.where(ocean, v / H_safe, 0)
umag_true = np.sqrt(u_true**2 + v_true**2)

log(f"psi peak: {psi_peak_Sv:.1f} Sv (canon target ACC ~232 Sv, N subpolar ~190, subtropical N/S ~120/75)")
log(f"|u| barotropic-transport peak: {np.sqrt(u**2+v**2).max():.1f} m²/s")
log(f"|u| depth-normalised peak: {umag_true.max()*100:.1f} cm/s, median {np.median(umag_true[ocean])*100:.2f} cm/s (canon: median ~13 cm/s, p99 84, WBC ~220)")

# ==== save output + intermediates ====
out_v12 = f"{PIPE}/step3_l4_currents_v12.npz"
np.savez_compressed(out_v12,
    psi=psi.astype(np.float32),
    u_transport=u.astype(np.float32), v_transport=v.astype(np.float32),
    u_true=u_true.astype(np.float32), v_true=v_true.astype(np.float32),
    H=H.astype(np.float32), r_field=r_field.astype(np.float32),
    land=land, solver=np.array([solver_used]),
    _meta=np.array([f"L4 v12 AMG solve, {solver_used}, psi_peak={psi_peak_Sv:.1f}Sv, resid={resid_true:.3e}, R_B={R_B}, R_CHAN={R_CHAN}, form_drag_rows={len(south_open_rows)}"]))
log(f"saved {out_v12} ({os.path.getsize(out_v12)/1e6:.1f} MB)")

# ==== audit 02: forcing map ====
log("audit 02: wind stress curl forcing")
fig, ax = plt.subplots(figsize=(20, 10), dpi=100)
disp = np.where(ocean, curl, np.nan)
vmax = np.nanpercentile(np.abs(disp), 99)
im = ax.imshow(disp, aspect='auto', cmap='RdBu_r', vmin=-vmax, vmax=vmax, extent=[0, 360, -90, 90])
plt.colorbar(im, ax=ax, shrink=0.7, label="curl(τ) [N/m³]")
ax.set_title("Audit 02: L5 wind stress curl (L4 forcing)")
ax.set_xlabel("lon"); ax.set_ylabel("lat")
plt.tight_layout(); plt.savefig(f"{OUT}/audit_02_curl_tau.png", dpi=100); plt.close()

# ==== audit 03: friction field ====
log("audit 03: friction field r(x,y)")
fig, ax = plt.subplots(figsize=(20, 10), dpi=100)
disp = np.where(ocean, r_field, np.nan)
im = ax.imshow(np.log10(disp), aspect='auto', cmap='viridis', extent=[0, 360, -90, 90])
plt.colorbar(im, ax=ax, shrink=0.7, label="log10 r(x,y)")
ax.set_title("Audit 03: friction r(x,y) = R_b/H + form-drag in unblocked SH band")
ax.set_xlabel("lon"); ax.set_ylabel("lat")
plt.tight_layout(); plt.savefig(f"{OUT}/audit_03_friction.png", dpi=100); plt.close()

# ==== audit 04: streamfunction ψ ====
log("audit 04: streamfunction ψ")
fig, ax = plt.subplots(figsize=(20, 10), dpi=100)
disp = np.where(ocean, psi/1e6, np.nan)
vmax = np.nanpercentile(np.abs(disp), 99)
im = ax.imshow(disp, aspect='auto', cmap='RdBu_r', vmin=-vmax, vmax=vmax, extent=[0, 360, -90, 90])
plt.colorbar(im, ax=ax, shrink=0.7, label="ψ [Sv]")
ax.set_title(f"Audit 04: streamfunction ψ (peak {psi_peak_Sv:.1f} Sv)")
ax.set_xlabel("lon"); ax.set_ylabel("lat")
plt.tight_layout(); plt.savefig(f"{OUT}/audit_04_streamfunction.png", dpi=100); plt.close()

# ==== audit 05: currents map ====
log("audit 05: currents map")
fig, ax = plt.subplots(figsize=(20, 10), dpi=100)
disp = np.where(ocean, umag_true*100, np.nan)   # cm/s
im = ax.imshow(disp, aspect='auto', cmap='magma', vmin=0, vmax=100, extent=[0, 360, -90, 90])
plt.colorbar(im, ax=ax, shrink=0.7, label="|u| cm/s")
ax.set_title(f"Audit 05: surface current speed (max {umag_true.max()*100:.0f} cm/s)")
ax.set_xlabel("lon"); ax.set_ylabel("lat")
plt.tight_layout(); plt.savefig(f"{OUT}/audit_05_currents.png", dpi=100); plt.close()

log(f"TOTAL WALL TIME {time.time()-t0:.1f}s")
print("=== DONE ===", flush=True)
