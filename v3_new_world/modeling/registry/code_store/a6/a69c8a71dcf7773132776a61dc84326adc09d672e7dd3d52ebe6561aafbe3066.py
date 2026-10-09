"""SST feedback: advect EBM T with L4 currents to produce SST anomaly field.
Then re-inject into L5's T_ann input for next iteration.

Steady-state SST balance under linear Newtonian relaxation to atmospheric equilibrium:
  u · ∇T + λ(T - T_eq) = 0
  =>  ΔT_ocean = -(u·∇T_eq) / λ
where λ is ocean-atmosphere thermal relaxation rate (1/months timescale).
"""
import numpy as np, os, time
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"
OUT = f"{PIPE}/l4_intermediates"

t0 = time.time()
def log(m): print(f"[{time.time()-t0:6.1f}s] {m}", flush=True)

# Load
log("loading L4 v12 currents + EBM T")
# Parse iteration number
import sys
ITER = int(sys.argv[1]) if len(sys.argv) > 1 else 1
ALPHA = float(sys.argv[2]) if len(sys.argv) > 2 else 0.3
print(f"[SST-FB] iteration {ITER}, α={ALPHA}")

l4 = np.load(f"{PIPE}/step3_l4_currents_v12.npz")
u_surf = l4["u_surface"].astype(np.float64)
v_surf = l4["v_surface"].astype(np.float64)
ebm = np.load(f"{PIPE}/step1_ebm_v0.npz")
T_ann_original = ebm["Tann"].astype(np.float64)
# For iterations > 1, use previous iteration's feedback T; else original
if ITER > 1 and f"Tann_feedback_iter{ITER-1}" in ebm.files:
    T_ann_current = ebm[f"Tann_feedback_iter{ITER-1}"].astype(np.float64)
    print(f"[SST-FB] starting from Tann_feedback_iter{ITER-1}")
else:
    T_ann_current = T_ann_original.copy()
    print("[SST-FB] starting from Tann_original")
land = np.load(f"{DATA}/g9_land_v3fix9.npy")

N_ROWS, N_COLS = land.shape
R_M = 6530.0 * 1.60934 * 1000
DLAT_RAD = np.deg2rad(180.0/N_ROWS)
DLON_RAD = np.deg2rad(360.0/N_COLS)
LAT = np.linspace(90 - 90/N_ROWS, -90 + 90/N_ROWS, N_ROWS)
phi = np.deg2rad(LAT)
cosp = np.cos(phi)
ocean = (land == 0)

# Compute EBM T gradient (∂T/∂x, ∂T/∂y on sphere)
log("computing T_eq gradient")
dT_dlam = (np.roll(T_ann_current, -1, axis=1) - np.roll(T_ann_current, 1, axis=1)) / (2*DLON_RAD)
dT_dx = dT_dlam / (R_M * cosp[:, None])
dT_dphi = np.zeros_like(T_ann_original)
dT_dphi[1:-1] = -(T_ann_current[2:] - T_ann_current[:-2]) / (2*DLAT_RAD)  # sign: LAT dec with row
dT_dy = dT_dphi / R_M

# Advection: u·∇T over ocean
adv = np.where(ocean, u_surf * dT_dx + v_surf * dT_dy, 0)
log(f"advection u·∇T range: [{adv.min():.3e}, {adv.max():.3e}] °C/s")

# Damping rate: λ ≈ 1/(3 months) = 1.3e-7 s⁻¹ (typical SST damping to atmospheric equilibrium)
LAMBDA_DAMP = 1.0 / (3 * 30 * 86400.0)   # 3 months damping
log(f"damping rate λ = {LAMBDA_DAMP:.3e} s⁻¹ (3-month timescale)")

# SST anomaly
SST_anom = np.where(ocean, -adv / LAMBDA_DAMP, 0)
# Cap extreme values (advection near coasts can blow up); real physical limit ~±10°C
SST_anom = np.clip(SST_anom, -8, 8)
log(f"SST anomaly range: [{SST_anom.min():.2f}, {SST_anom.max():.2f}] °C")

pct = np.percentile(SST_anom[ocean], [1, 25, 50, 75, 99])
log(f"SST anom percentiles: 1={pct[0]:.2f}, 25={pct[1]:.2f}, 50={pct[2]:.2f}, 75={pct[3]:.2f}, 99={pct[4]:.2f} °C")

# Check WBC signatures
# Palantine: 30-41°N, lon 69-74 → warm anomaly
row_lo = np.argmin(np.abs(LAT - 41)); row_hi = np.argmin(np.abs(LAT - 30))
col_lo = int(69/360 * N_COLS); col_hi = int(74/360 * N_COLS)
palantine_region = SST_anom[row_lo:row_hi, col_lo:col_hi]
log(f"Palantine region (30-41°N, 69-74°E): SST anom peak {palantine_region.max():.2f}°C, mean {palantine_region[palantine_region>0].mean() if (palantine_region>0).any() else 0:.2f}°C (canon +3°C)")

# Sill region: 55-70°N, 90-110°E
row_lo = np.argmin(np.abs(LAT - 70)); row_hi = np.argmin(np.abs(LAT - 55))
col_lo = int(90/360 * N_COLS); col_hi = int(110/360 * N_COLS)
sill_region = SST_anom[row_lo:row_hi, col_lo:col_hi]
log(f"Sill region (55-70°N, 90-110°E): SST anom peak {sill_region.max():.2f}°C, mean {sill_region[sill_region>0].mean() if (sill_region>0).any() else 0:.2f}°C (canon: +5-15°C Norway-effect target)")

# ==== update T for next L5 iteration ====
T_ann_updated = T_ann_current + ALPHA * SST_anom  # under-relaxed
log(f"T_ann_updated range: [{T_ann_updated.min():.1f}, {T_ann_updated.max():.1f}] °C (was [{T_ann_original.min():.1f}, {T_ann_original.max():.1f}])")
dT_this_iter = np.abs(T_ann_updated - T_ann_current)
print(f"[SST-FB] convergence: max ΔT = {dT_this_iter.max():.2f}°C, p95 ΔT = {np.percentile(dT_this_iter, 95):.2f}°C, mean = {dT_this_iter.mean():.3f}°C")

# Save SST anomaly and updated T
np.savez_compressed(f"{OUT}/sst_feedback_iter1.npz",
    SST_anom=SST_anom.astype(np.float32),
    T_ann_updated=T_ann_updated.astype(np.float32),
    LAMBDA_DAMP=LAMBDA_DAMP)

# Also save into pipeline dir with a name L5 v1 script can read
# Modify EBM v0 to include Tann_feedback (don't overwrite Tann)
ebm_updated = dict(ebm)
ebm_updated[f"Tann_feedback_iter{ITER}"] = T_ann_updated.astype(np.float32)
np.savez_compressed(f"{PIPE}/step1_ebm_v0.npz", **ebm_updated)
log(f"stored Tann_feedback_iter{ITER} in step1_ebm_v0.npz")

# ==== render audit maps ====
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(20, 10), dpi=100)
disp = np.where(ocean, SST_anom, np.nan)
im = ax.imshow(disp, aspect='auto', cmap='RdBu_r', vmin=-5, vmax=5, extent=[0, 360, -90, 90])
plt.colorbar(im, ax=ax, shrink=0.7, label="SST anomaly (°C)")
ax.imshow(np.where(land==1, 1.0, np.nan), aspect='auto', cmap='gray_r', vmin=0, vmax=1, extent=[0,360,-90,90], alpha=0.8)
# annotate key regions
ax.plot([72], [35], 'go', markersize=8); ax.annotate("Palantine WBC", (72, 35), color='yellow', fontsize=10, xytext=(90, 20), arrowprops=dict(arrowstyle='->', color='yellow'))
ax.plot([100], [60], 'y*', markersize=15); ax.annotate("The Sill", (100, 60), color='yellow', fontsize=10, xytext=(130, 75), arrowprops=dict(arrowstyle='->', color='yellow'))
ax.plot([152], [-34], 'go', markersize=8); ax.annotate("Kethara WBC", (152, -34), color='yellow', fontsize=10, xytext=(170, -20), arrowprops=dict(arrowstyle='->', color='yellow'))
ax.set_xlabel("lon"); ax.set_ylabel("lat")
ax.set_title(f"SST anomaly from L4 currents (iter 1)\nPalantine peak {palantine_region.max():+.1f}°C, Sill region peak {sill_region.max():+.1f}°C")
plt.tight_layout(); plt.savefig(f"{OUT}/audit_30_sst_anomaly_iter{ITER}.png", dpi=100); plt.close()
log(f"wrote audit_30_sst_anomaly_iter{ITER}.png")

log(f"TOTAL {time.time()-t0:.1f}s")
print("=== SST FEEDBACK ITER 1 DONE ===")
