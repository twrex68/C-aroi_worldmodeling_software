"""Step 3: L4 v0 — analytic Sverdrup interior transport.
β · ∂ψ/∂x = curl(τ)/ρ  =>  ψ(x,y) = ∫_x^{east coast} curl(τ)/(β·ρ) dx'
Missing: western boundary current (Stommel/Munk closure). Add in later iterations.
"""
import numpy as np, os, time
from PIL import Image
_home = os.path.expanduser("~")
PIPE = f"{_home}/mnt/Cëaroi Worldbuilding/reference/data-archive/v12/pipeline"
DATA = f"{_home}/mnt/Cëaroi Worldbuilding/reference/data-archive/v12"
t0 = time.time()

land_full = np.load(f"{DATA}/g9_land_v3fix9.npy")
wind = np.load(f"{PIPE}/step2_l5_winds_v0.npz")
curl_full = wind["curl_tau_ann"].astype(np.float64)

N_ROWS, N_COLS = 2625, 5250
LAT = np.linspace(90-90/N_ROWS, -90+90/N_ROWS, N_ROWS)
phi = np.deg2rad(LAT)
DLAM = np.deg2rad(360.0/N_COLS)
R_M = 6530.0 * 1.60934 * 1000
OMEGA = 2*np.pi/(28*3600)
RHO_W = 1025.0

cosp = np.cos(phi)
safe = np.abs(cosp) > 5e-3
beta = 2*OMEGA*cosp/R_M

# curl/(β·ρ) — Sverdrup integrand — has units m/s (velocity)
# We integrate westward in x: dx = R·cosφ·dλ
# ψ(j) = sum_{k=j}^{east} curl_k/(β·ρ) · R·cosφ·DLAM  (integrating from j eastward to eastern coast)
# For a closed ocean basin (periodic longitude), pick the boundary condition ψ=0 at each cell's eastern coast

curl_over_bp = np.zeros_like(curl_full)
for i in range(N_ROWS):
    if safe[i]:
        curl_over_bp[i] = curl_full[i] / (beta[i] * RHO_W)

# For each row, walk eastward across each contiguous ocean segment, integrating westward
ocean = (land_full == 0)
psi = np.zeros_like(curl_full)

# Efficient: for each row, cumulative-sum from EAST edge of each segment to WEST edge
# Along a row: identify runs of consecutive ocean cells (with longitude wraparound), then
# cumulate curl_over_bp * R·cosφ·DLAM going westward (right→left).
for i in range(N_ROWS):
    if not safe[i]: continue
    row_ocean = ocean[i]
    if not row_ocean.any(): continue
    dx = R_M * cosp[i] * DLAM  # meters per cell in longitude
    # Find contiguous ocean segments, handling wrap
    # Doubled-row trick to handle wraparound cleanly
    idx = np.where(row_ocean)[0]
    if len(idx) == N_COLS:
        # Entire row is ocean → periodic; no boundary, so integral must satisfy periodicity
        # Set ψ=0 at longitude 0 as arbitrary constant
        integrand = curl_over_bp[i] * dx
        cum_west = np.concatenate([[0], np.cumsum(integrand[:-1])])
        psi[i] = -cum_west  # westward integration, sign convention
    else:
        # Find segments: split row at land cells
        # Traverse with wrap-around
        # simplest: rotate row so it starts at first land, then process segments
        first_land = np.where(~row_ocean)[0][0]
        rotated = np.roll(row_ocean, -first_land)
        rot_curl = np.roll(curl_over_bp[i] * dx, -first_land)
        # segments in rotated: starts where rotated goes False→True; ends where True→False
        edges = np.diff(np.concatenate([[False], rotated, [False]]).astype(int))
        seg_starts = np.where(edges == 1)[0]
        seg_ends = np.where(edges == -1)[0]  # exclusive
        psi_rot = np.zeros(N_COLS)
        for s, e in zip(seg_starts, seg_ends):
            # segment [s..e), westward integrand cumulative from east (e-1) to west (s)
            seg = rot_curl[s:e]
            # ψ at position k (starting from west boundary s): integrate curl from k+1 to e-1
            # implementation: cumulative sum from east; at east boundary ψ=0
            cum_from_east = np.cumsum(seg[::-1])[::-1]
            # cum_from_east[k] = sum of seg[k:e-s]
            # But ψ at position s+k should be -∫_{x_k}^{x_east} curl/(βρ) dx (Sverdrup with ψ=0 at east)
            psi_rot[s:e] = -cum_from_east
        # Un-rotate
        psi[i] = np.roll(psi_rot, first_land)

psi[~ocean] = 0
psi_peak_Sv = np.abs(psi).max() / 1e6
print(f"Sverdrup interior |ψ| peak: {psi_peak_Sv:.1f} Sv")
print(f"|ψ| by latitude bands: N-mid {np.abs(psi[np.abs(LAT-40)<5]).max()/1e6:.1f} Sv, "
      f"tropical {np.abs(psi[np.abs(LAT)<20]).max()/1e6:.1f} Sv, "
      f"S-mid {np.abs(psi[np.abs(LAT+40)<5]).max()/1e6:.1f} Sv")

# Derive u, v from ψ
DPHI = np.deg2rad(180.0/N_ROWS)
u = np.zeros_like(psi); v = np.zeros_like(psi)
u[1:-1] = (1.0/(R_M*2*DPHI)) * (psi[2:] - psi[:-2])
psi_east = np.roll(psi, -1, axis=1); psi_west = np.roll(psi, 1, axis=1)
cosp_2D = np.broadcast_to(cosp[:,None], (N_ROWS, N_COLS))
v = np.where(safe[:,None], (psi_east - psi_west)/(R_M*cosp_2D*2*DLAM), 0)

umag = np.sqrt(u**2 + v**2); umag[~ocean] = 0
print(f"|u_current| peak: {umag.max():.3f} m/s, ocean-mean: {umag[ocean].mean():.4f} m/s")

np.savez_compressed(f"{PIPE}/step3_l4_currents_v0.npz",
    psi=psi.astype(np.float32), u=u.astype(np.float32), v=v.astype(np.float32),
    solver=np.array(["Sverdrup interior (no western boundary current); v0"]),
    _meta=np.array([f"L4 Sverdrup v0, ψ peak {psi_peak_Sv:.1f} Sv, u max {umag.max():.2f} m/s"]))
print(f"saved: {os.path.getsize(f'{PIPE}/step3_l4_currents_v0.npz')/1e6:.1f} MB in {time.time()-t0:.1f}s")
