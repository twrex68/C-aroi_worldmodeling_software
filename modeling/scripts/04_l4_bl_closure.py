"""L4 v1 — apply Stommel analytic western-boundary-layer closure to Sverdrup interior.

The Sverdrup interior (β·∂ψ/∂x = curl(τ)/ρ, integrated westward from ψ=0 at east
coast) is correct in the interior but leaves ψ ≠ 0 at each western coast, producing
the artifactual coastal current spikes the postmortem noted.

Classical Stommel closure (r∇²ψ + β·∂ψ/∂x = curl(τ)/ρ with r as Rayleigh friction):
    ψ_full(x,y) = ψ_Sverdrup(x,y) - ψ_Sv(x_west, y) · exp(-(x - x_west)/δ(y))
where δ(y) = r/β(y) is the Stommel BL width (~60–120 km on Cëaroi).

Preserves the interior (already the right sign/order per the postmortem), enforces
ψ=0 exactly at the western coast, and produces the physical western intensification
that closes each gyre. Does NOT solve the numerical PDE — the closure is the
textbook analytic solution to the boundary layer, so no linear solve is needed.

Reads: step3_l4_currents_v0.npz (Sverdrup interior, do-not-consume flagged).
Writes: step3_l4_currents_v1.npz (usable L4 v0 output).
Original v0.npz kept in place per preservation rule.
"""
import numpy as np, os, time
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
PIPE = f"{BASE}/reference/data-archive/v12/pipeline"
DATA = f"{BASE}/reference/data-archive/v12"

t0 = time.time()
def log(m): print(f"[{time.time()-t0:6.1f}s] {m}", flush=True)

R_M = 6530.0 * 1.60934 * 1000
OMEGA = 2*np.pi/(28*3600)
R_FRICTION = 1e-6
COS_SAFE = 5e-3

log("loading Sverdrup interior + land mask")
sv = np.load(f"{PIPE}/step3_l4_currents_v0.npz")
psi_sv = sv["psi"].astype(np.float64)
land = np.load(f"{DATA}/g9_land_v3fix9.npy")
ocean = (land == 0)
N_ROWS, N_COLS = land.shape
LAT = np.linspace(90 - 90/N_ROWS, -90 + 90/N_ROWS, N_ROWS)
phi = np.deg2rad(LAT)
DLAM = np.deg2rad(360.0/N_COLS)
DPHI = np.deg2rad(180.0/N_ROWS)
cosp = np.cos(phi)
beta = 2*OMEGA*cosp/R_M
safe = np.abs(cosp) > COS_SAFE
log(f"grid {N_ROWS}x{N_COLS}, Sverdrup |ψ| peak {np.abs(psi_sv).max()/1e6:.1f} Sv (pre-closure)")

# Pre-check peak locations to understand what's driving the huge coastal numbers
pre_peak_idx = np.unravel_index(np.argmax(np.abs(psi_sv)), psi_sv.shape)
log(f"pre-closure peak at row {pre_peak_idx[0]} (lat {LAT[pre_peak_idx[0]]:.2f}°), col {pre_peak_idx[1]} = {psi_sv[pre_peak_idx]/1e6:.1f} Sv")

# ---- apply BL closure per row per segment ----
psi_full = psi_sv.copy()
n_seg_processed = 0
delta_min_km, delta_max_km = np.inf, 0.0
delta_at_45 = None

for i in range(N_ROWS):
    if not safe[i]:
        continue
    row_ocean = ocean[i]
    if not row_ocean.any():
        continue
    dx = R_M * cosp[i] * DLAM
    delta = R_FRICTION / beta[i]
    delta_min_km = min(delta_min_km, delta/1000)
    delta_max_km = max(delta_max_km, delta/1000)
    if abs(LAT[i] - 45.0) < 0.1 and delta_at_45 is None:
        delta_at_45 = (delta/1000, delta/dx)

    if row_ocean.all():
        # Fully periodic row — no west boundary anchor; leave interior as-is.
        continue

    first_land = np.where(~row_ocean)[0][0]
    rotated = np.roll(row_ocean, -first_land)
    psi_rot = np.roll(psi_full[i], -first_land)
    edges = np.diff(np.concatenate([[False], rotated, [False]]).astype(int))
    seg_starts = np.where(edges == 1)[0]
    seg_ends = np.where(edges == -1)[0]

    for s, e in zip(seg_starts, seg_ends):
        psi_west = psi_rot[s]
        offsets = np.arange(e - s)
        correction = -psi_west * np.exp(-offsets * dx / delta)
        psi_rot[s:e] += correction
        n_seg_processed += 1

    psi_full[i] = np.roll(psi_rot, first_land)

log(f"processed {n_seg_processed} ocean segments; δ range {delta_min_km:.0f}–{delta_max_km:.0f} km"
    + (f"; at 45° δ={delta_at_45[0]:.0f} km = {delta_at_45[1]:.1f} cells" if delta_at_45 else ""))

# ---- verify closure ----
row_mid = np.argmin(np.abs(LAT - 40.0))
row_ocean_m = ocean[row_mid]
if not row_ocean_m.all() and row_ocean_m.any():
    first_land = np.where(~row_ocean_m)[0][0]
    rotated = np.roll(row_ocean_m, -first_land)
    psi_check = np.roll(psi_full[row_mid], -first_land)
    edges = np.diff(np.concatenate([[False], rotated, [False]]).astype(int))
    seg_starts = np.where(edges == 1)[0]
    seg_ends = np.where(edges == -1)[0]
    log(f"row @ {LAT[row_mid]:.1f}° sanity check ({len(seg_starts)} segments):")
    for s, e in zip(seg_starts[:4], seg_ends[:4]):
        log(f"  seg len {e-s} cells: |ψ_west|={abs(psi_check[s])/1e6:.3f} Sv (should be ~0), "
            f"|ψ_east|={abs(psi_check[e-1])/1e6:.3f} Sv, peak {np.abs(psi_check[s:e]).max()/1e6:.1f} Sv")

psi_full[~ocean] = 0
psi_peak = np.abs(psi_full).max()/1e6
log(f"|ψ_full| peak: {psi_peak:.1f} Sv")
log(f"|ψ| by band: N-mid(35–45°N) {np.abs(psi_full[(LAT>35)&(LAT<45)]).max()/1e6:.1f} Sv, "
    f"tropical(|lat|<20°) {np.abs(psi_full[np.abs(LAT)<20]).max()/1e6:.1f} Sv, "
    f"S-mid(35–45°S) {np.abs(psi_full[(LAT<-35)&(LAT>-45)]).max()/1e6:.1f} Sv")

# ---- derive u, v (barotropic transport streamfunction convention, m^2/s) ----
u = np.zeros_like(psi_full); v = np.zeros_like(psi_full)
u[1:-1] = (1.0/(R_M*2*DPHI)) * (psi_full[2:] - psi_full[:-2])
psi_east = np.roll(psi_full, -1, axis=1); psi_west = np.roll(psi_full, 1, axis=1)
cosp_2D = np.broadcast_to(cosp[:, None], (N_ROWS, N_COLS))
v = np.where(safe[:, None], (psi_east - psi_west)/(R_M*cosp_2D*2*DLAM), 0)
umag = np.sqrt(u**2 + v**2); umag[~ocean] = 0
log(f"|u| peak: {umag.max():.3f} m²/s, ocean-mean: {umag[ocean].mean():.4f} m²/s, "
    f"ocean-median: {np.median(umag[ocean]):.4f} m²/s")

# 99th percentile — the true typical current, not the coastal peak
u_99 = np.percentile(umag[ocean], 99)
u_999 = np.percentile(umag[ocean], 99.9)
log(f"|u| percentiles: 99% = {u_99:.3f}, 99.9% = {u_999:.3f} m²/s (target: peak <2 assuming H≈1)")

# WBC sanity: currents should intensify near west coasts in mid-latitudes
mid_north = (LAT > 25) & (LAT < 45)
umag_mid = umag[mid_north]
if (umag_mid > 0).any():
    log(f"NH mid-lat currents: mean {umag_mid[umag_mid>0].mean():.4f}, "
        f"95pct {np.percentile(umag_mid[umag_mid>0], 95):.3f}, "
        f"peak {umag_mid.max():.3f} m²/s")

meta = (f"L4 Stommel v0 (v1 file): Sverdrup interior + analytic Stommel western-BL closure "
        f"ψ_BL=−ψ_west·exp(−(x−x_west)/δ), δ=r/β with r={R_FRICTION:.0e}. "
        f"ψ_peak={psi_peak:.1f} Sv, |u|_peak={umag.max():.3f} m²/s, |u|_99pct={u_99:.3f} m²/s, "
        f"segments_processed={n_seg_processed}, δ_range={delta_min_km:.0f}–{delta_max_km:.0f} km")

out = f"{PIPE}/step3_l4_currents_v1.npz"
np.savez_compressed(out,
    psi=psi_full.astype(np.float32), u=u.astype(np.float32), v=v.astype(np.float32),
    solver=np.array(["Sverdrup interior + analytic Stommel western-BL closure"]),
    _meta=np.array([meta]))
log(f"saved {out} ({os.path.getsize(out)/1e6:.1f} MB)")
log(f"TOTAL {time.time()-t0:.1f}s")
print("=== DONE ===", flush=True)
