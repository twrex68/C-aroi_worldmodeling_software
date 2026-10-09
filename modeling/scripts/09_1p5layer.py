"""1.5-layer reduced-gravity diagnostic for L4 v12.

Physics: treat ocean as an active thermocline layer of variable thickness h(x,y)
over a motionless abyss. Luyten-Pedlosky-Stommel thermocline theory gives:
  h²(x,y) = h₀² + 2·f·ψ/g'
where h₀ is reference thermocline depth (at eastern boundary or equator),
g' = g·Δρ/ρ ≈ 0.036 m/s² (Cëaroi) is reduced gravity.

Consequences:
  - Anticyclonic gyre (positive ψ NH, negative ψ SH): thermocline THICKENS
    (Ekman convergence at surface → downwelling → deeper warm layer)
  - Cyclonic gyre: thermocline THINS
  - Surface velocity u_surf = -(1/h)·∂ψ/∂y concentrates transport in the
    active layer, giving natural WBC intensification without ad-hoc H_thermo.

Also computes:
  - h(x,y) field
  - Surface velocities from 1.5-layer relation + Ekman drift
  - Update L4 output file
"""
import numpy as np, os, time
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"
OUT = f"{PIPE}/l4_intermediates"

t0 = time.time()
def log(m): print(f"[{time.time()-t0:6.1f}s] {m}", flush=True)

# ==== constants ====
R_M = 6530.0 * 1.60934 * 1000
OMEGA = 2*np.pi/(28*3600)
G_CE = 1.215 * 9.81                # Cëaroi surface gravity
G_PRIME = G_CE * 0.003             # reduced gravity: Δρ/ρ ≈ 3‰ across thermocline
RHO_A = 1.42
CD_OCEAN = 1.3e-3
H0_REF = 350.0                     # reference thermocline depth (m) at zero-ψ
H_MIN = 100.0                       # floor: mixed-layer minimum
H_MAX = 1500.0                     # ceiling: max thermocline depth
COS_SAFE = 5e-3

log("loading L4 v12 + geometry + winds")
l4 = np.load(f"{PIPE}/step3_l4_currents_v12.npz")
psi = l4["psi"].astype(np.float64)
land = np.load(f"{DATA}/g9_land_v3fix9.npy")
elev = np.load(f"{DATA}/g9_elev_v3fix9.npy")
wind = np.load(f"{PIPE}/step2_l5_winds_v0.npz")
tau_u = wind["tau_u_ann"].astype(np.float64)
tau_v = wind["tau_v_ann"].astype(np.float64)

N_ROWS, N_COLS = land.shape
LAT = np.linspace(90 - 90/N_ROWS, -90 + 90/N_ROWS, N_ROWS)
phi = np.deg2rad(LAT)
DLAM = np.deg2rad(360.0/N_COLS)
DPHI = np.deg2rad(180.0/N_ROWS)
cosp = np.cos(phi)
sinp = np.sin(phi)
f_coriolis = 2*OMEGA*sinp
ocean = (land == 0)
safe_row = np.abs(cosp) > COS_SAFE

log(f"grid {N_ROWS}x{N_COLS}, ψ peak {np.abs(psi).max()/1e6:.1f} Sv")

# ==== 1.5-layer thermocline depth h(x,y) ====
# h² = h₀² + 2·f·ψ/g'
# NH anticyclonic gyre (ψ>0) → h² > h₀² → thicker; SH anticyclonic (ψ<0) → f<0 also → h² > h₀² → thicker
# So the RIGHT formula uses f·ψ where BOTH have appropriate sign.
log(f"computing thermocline depth h(x,y); h₀ = {H0_REF} m, g' = {G_PRIME:.4f} m/s²")
h_sq = H0_REF**2 + 2 * f_coriolis[:, None] * psi / G_PRIME
# Clip: floor and ceiling
h_sq_clipped = np.clip(h_sq, H_MIN**2, H_MAX**2)
h = np.sqrt(h_sq_clipped)
# Zero over land
h = np.where(ocean, h, 0)
h_ocean = h[ocean]
log(f"h(x,y) stats (ocean only): min {h_ocean.min():.0f}, median {np.median(h_ocean):.0f}, max {h_ocean.max():.0f} m")
log(f"  h percentiles: 10%={np.percentile(h_ocean, 10):.0f}, 90%={np.percentile(h_ocean, 90):.0f}")

# Count clipped cells
n_clip_low = int((h_sq < H_MIN**2).sum())
n_clip_high = int((h_sq > H_MAX**2).sum())
log(f"  clipped: {n_clip_low} cells at h_min={H_MIN}m ({100*n_clip_low/ocean.sum():.2f}%), {n_clip_high} cells at h_max={H_MAX}m ({100*n_clip_high/ocean.sum():.2f}%)")

# ==== 1.5-layer surface velocities ====
# u_active_layer = -(1/h) · ∂ψ/∂y  (barotropic transport ψ concentrated in top h meters)
log("computing 1.5-layer surface velocities")
u_int = np.zeros_like(psi); v_int = np.zeros_like(psi)
u_int[1:-1] = -(1.0/(R_M*2*DPHI)) * (psi[2:] - psi[:-2])
psi_east = np.roll(psi, -1, axis=1); psi_west = np.roll(psi, 1, axis=1)
cosp_2D = np.broadcast_to(cosp[:, None], psi.shape)
v_int = np.where(safe_row[:, None], (psi_east - psi_west)/(R_M*cosp_2D*2*DLAM), 0)

# Divide by h (active-layer thickness), not by full H
h_safe = np.where(h > 0, h, 1.0)
u_geo_15 = np.where(ocean, u_int / h_safe, 0)
v_geo_15 = np.where(ocean, v_int / h_safe, 0)

# Add Ekman drift (surface layer wind response)
tau_mag = np.sqrt(tau_u**2 + tau_v**2)
U_wind_mag = np.sqrt(tau_mag / (RHO_A * CD_OCEAN + 1e-30))
u_wind = np.where(tau_mag > 1e-6, U_wind_mag * tau_u / (tau_mag + 1e-30), 0)
v_wind = np.where(tau_mag > 1e-6, U_wind_mag * tau_v / (tau_mag + 1e-30), 0)
sign = np.where(LAT[:, None] >= 0, 1.0, -1.0)
c45, s45 = np.cos(np.deg2rad(45.0)), np.sin(np.deg2rad(45.0))
u_ek = 0.025 * (c45 * u_wind + sign * s45 * v_wind)
v_ek = 0.025 * (-sign * s45 * u_wind + c45 * v_wind)

u_surf_15 = np.where(ocean, u_geo_15 + u_ek, 0)
v_surf_15 = np.where(ocean, v_geo_15 + v_ek, 0)
umag_surf = np.sqrt(u_surf_15**2 + v_surf_15**2)
umag_geo = np.sqrt(u_geo_15**2 + v_geo_15**2)

pct_surf = np.percentile(umag_surf[ocean]*100, [50, 90, 99, 99.9])
pct_geo = np.percentile(umag_geo[ocean]*100, [50, 90, 99, 99.9])
log(f"1.5-layer surface speed (cm/s): p50={pct_surf[0]:.1f}, p90={pct_surf[1]:.1f}, p99={pct_surf[2]:.1f}, p99.9={pct_surf[3]:.1f}")
log(f"  geostrophic-only (cm/s): p50={pct_geo[0]:.1f}, p99={pct_geo[2]:.1f}")
log(f"  canon: p50~13, p99~84, WBC ~220 cm/s")

# ==== WBC intensification with 1.5-layer velocities ====
# Sample NH mid-lat: find local |v_geo_15| max near west coasts
def wbc_intens_check(lat_lo, lat_hi):
    rows = np.where((LAT > lat_lo) & (LAT < lat_hi))[0]
    ratios = []
    for i in rows:
        if not ocean[i].any() or ocean[i].all(): continue
        row = ocean[i]
        for j in range(1, N_COLS):
            if row[j] and not row[j-1]:
                near = []; k = j
                while k < N_COLS and row[k] and (k-j) < 15:
                    near.append(np.abs(v_geo_15[i, k])); k += 1
                far = []
                while k < N_COLS and row[k]:
                    far.append(np.abs(v_geo_15[i, k])); k += 1
                if len(near) > 5 and len(far) > 10:
                    ratios.append(max(near) / (np.median(far) + 1e-30))
    return ratios

nh_ratios = wbc_intens_check(25, 45)
sh_ratios = wbc_intens_check(-45, -25)
all_r = nh_ratios + sh_ratios
log(f"1.5-layer WBC intensification: N={len(all_r)}, median {np.median(all_r):.1f}, p90 {np.percentile(all_r, 90):.1f}, max {max(all_r):.1f} (canon ~5+)")

# ==== update L4 output file ====
log("updating step3_l4_currents_v12.npz with 1.5-layer fields")
existing = dict(np.load(f"{PIPE}/step3_l4_currents_v12.npz"))
existing["h_thermocline"] = h.astype(np.float32)
existing["u_surface_15"] = u_surf_15.astype(np.float32)
existing["v_surface_15"] = v_surf_15.astype(np.float32)
existing["u_geostrophic_15"] = u_geo_15.astype(np.float32)
existing["v_geostrophic_15"] = v_geo_15.astype(np.float32)
# Replace old u_surface, v_surface (which used fixed H_thermo=500) with 1.5-layer version
existing["u_surface"] = u_surf_15.astype(np.float32)
existing["v_surface"] = v_surf_15.astype(np.float32)
np.savez_compressed(f"{PIPE}/step3_l4_currents_v12.npz", **existing)
log(f"saved (size: {os.path.getsize(f'{PIPE}/step3_l4_currents_v12.npz')/1e6:.1f} MB)")

# ==== audit map ====
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(20, 10), dpi=100)
disp = np.where(ocean, h, np.nan)
im = ax.imshow(disp, aspect='auto', cmap='viridis', vmin=50, vmax=1000, extent=[0,360,-90,90])
plt.colorbar(im, ax=ax, shrink=0.7, label="thermocline depth h (m)")
ax.imshow(np.where(land==1, 1.0, np.nan), aspect='auto', cmap='gray_r', vmin=0, vmax=1, extent=[0,360,-90,90], alpha=0.7)
ax.set_title(f"1.5-layer thermocline depth h(x,y) — deep under gyre centers, shallow near equator/cyclonic\nrange [{h[ocean].min():.0f}, {h[ocean].max():.0f}] m")
ax.set_xlabel("lon"); ax.set_ylabel("lat")
plt.tight_layout(); plt.savefig(f"{OUT}/audit_40_thermocline_h.png", dpi=100); plt.close()

fig, ax = plt.subplots(figsize=(20, 10), dpi=100)
disp = np.where(ocean, umag_surf*100, np.nan)
im = ax.imshow(disp, aspect='auto', cmap='magma', vmin=0, vmax=np.nanpercentile(disp, 99), extent=[0,360,-90,90])
plt.colorbar(im, ax=ax, shrink=0.7, label="|u| cm/s")
ax.imshow(np.where(land==1, 1.0, np.nan), aspect='auto', cmap='gray_r', vmin=0, vmax=1, extent=[0,360,-90,90], alpha=0.8)
ax.set_title(f"1.5-layer surface currents (geostrophic in top h(x,y) + Ekman drift)\np50={pct_surf[0]:.0f} cm/s, p99={pct_surf[2]:.0f} cm/s")
ax.set_xlabel("lon"); ax.set_ylabel("lat")
plt.tight_layout(); plt.savefig(f"{OUT}/audit_41_currents_15layer.png", dpi=100); plt.close()

log(f"wrote audit maps")
log(f"TOTAL {time.time()-t0:.1f}s")
print("=== 1.5-LAYER DIAGNOSTIC DONE ===")
