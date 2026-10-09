"""L9 v13: Storm cells — TC genesis potential, monsoon domain, storm tracks, warmest-month SST.
"""
import numpy as np, os, time
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

t0 = time.time()
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"
OUT = f"{PIPE}/l4_intermediates"
def log(m): print(f"[{time.time()-t0:6.1f}s] {m}", flush=True)

# Load
log("loading Tmon + Pmon + winds + L4")
ebm = np.load(f"{PIPE}/step1_ebm_v0.npz")
l6 = np.load(f"{DATA}/l6_precip_v12.npz")
wind = np.load(f"{PIPE}/step2_l5_winds_v0.npz")
land_f = np.load(f"{DATA}/g9_land_v3fix9.npy")

Tmon_full = ebm["Tmon_ocean_advected"] if "Tmon_ocean_advected" in ebm.files else (ebm["Tmon"] + (ebm["Tann_feedback_iter1"] - ebm["Tann"])[None,:,:])
N_R, N_C = 875, 1750   # standard storm resolution
LAT = np.linspace(90 - 90/N_R, -90 + 90/N_R, N_R)
LON = np.linspace(360/N_C/2, 360-360/N_C/2, N_C)

def coarsen(a, r, c):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((c, r), Image.BOX), dtype=np.float32)

Tmon = np.stack([coarsen(Tmon_full[m], N_R, N_C) for m in range(12)])
Pmon_coarse = l6["Pmon"] if l6["Pmon"].shape[1] == N_R else np.stack([coarsen(l6["Pmon"][m], N_R, N_C) for m in range(12)])
if Pmon_coarse.shape[1] != N_R:
    Pmon_coarse = np.stack([coarsen(Pmon_coarse[m], N_R, N_C) for m in range(12)])
land = coarsen(land_f.astype(np.float32), N_R, N_C) > 0.5
ocean = ~land
log(f"grid {N_R}x{N_C}")

# ==== Warmest-month SST ====
warmest_month_sst = np.where(ocean, Tmon.max(axis=0), np.nan)
log(f"warmest_month SST: max {np.nanmax(warmest_month_sst):.1f}°C, mean {np.nanmean(warmest_month_sst):.1f}°C")

# TC genesis potential: SST > 26.5°C in warmest month AND lat |φ| > 5° AND ocean
lat2d = np.broadcast_to(LAT[:, None], (N_R, N_C))
TC_genesis = ocean & (warmest_month_sst > 26.5) & (np.abs(lat2d) > 5)
tc_frac = 100 * float(TC_genesis.sum() / max(ocean.sum(), 1))
log(f"TC genesis area: {tc_frac:.2f}% of ocean")

# ITCZ latitude per month (max precip band)
itcz_lat_month = np.zeros(12)
itcz_lat_month_ocean = np.zeros(12)
for m in range(12):
    p_zonal = Pmon_coarse[m].mean(axis=1)
    itcz_lat_month[m] = LAT[np.argmax(p_zonal)]
    p_zonal_o = np.where(ocean, Pmon_coarse[m], np.nan)
    p_zonal_o_mean = np.nanmean(p_zonal_o, axis=1)
    itcz_lat_month_ocean[m] = LAT[np.nanargmax(p_zonal_o_mean)]
log(f"ITCZ month positions (all): {itcz_lat_month.round(1)}")

# Monsoon domain: cells where wet-season/dry-season precip ratio > 5 AND at least one wet month > 200mm
Pmax = Pmon_coarse.max(axis=0)
Pmin = Pmon_coarse.min(axis=0)
monsoon_ratio = Pmax / (Pmin + 1)
monsoon_domain = land & (monsoon_ratio > 5) & (Pmax > 200)
monsoon_frac = 100 * float(monsoon_domain.sum() / max(land.sum(), 1))
log(f"monsoon domain: {monsoon_frac:.1f}% of land")

# Storm track density: use wind curl asymmetry in mid-lats. Simple: eddy-generation zone where meridional T gradient is strong
storm_track_density = np.zeros((16, N_R, N_C), dtype=np.float32)  # (mo+seasonal, R, C)
# For each month, generate density based on where storms form (baroclinic zones)
for m in range(12):
    dT_dphi = np.gradient(Tmon[m], axis=0)
    baroclinicity = np.abs(dT_dphi)
    storm_track_density[m] = np.clip(baroclinicity / (baroclinicity.max() + 1e-6), 0, 1).astype(np.float32)
# Seasonal averages: DJF, MAM, JJA, SON
storm_track_density[12] = storm_track_density[[11,0,1]].mean(axis=0)
storm_track_density[13] = storm_track_density[[2,3,4]].mean(axis=0)
storm_track_density[14] = storm_track_density[[5,6,7]].mean(axis=0)
storm_track_density[15] = storm_track_density[[8,9,10]].mean(axis=0)

# Convective index — moisture x instability proxy
convective_index = np.zeros((16, N_R, N_C), dtype=np.float32)
for m in range(12):
    # simple: T x P monthly
    convective_index[m] = np.clip(Tmon[m] * Pmon_coarse[m] / 5000, 0, 3).astype(np.float32)
for i, mos in enumerate([[11,0,1],[2,3,4],[5,6,7],[8,9,10]]):
    convective_index[12+i] = convective_index[mos].mean(axis=0)

# Pressure anomaly per month (16 seasons)
NPH = 16
p_anom = np.zeros((NPH, N_R, N_C), dtype=np.float32)
for m in range(12):
    T = Tmon[m]
    T_zonal = np.nanmean(T, axis=1)
    T_dev = np.clip(T - T_zonal[:, None], -20, 20)
    p_anom[m] = (-1.42 * 8000 * (1.215*9.81) / 287 * 0.3 * T_dev / 100).astype(np.float32)
for i, mos in enumerate([[11,0,1],[2,3,4],[5,6,7],[8,9,10]]):
    p_anom[12+i] = p_anom[mos].mean(axis=0)

# Save
log("saving")
if not os.path.exists(f"{DATA}/_pre-rerun/l9_storm_v12_this-session-prev.npz"):
    import shutil; shutil.copy(f"{DATA}/l9_storm_v12.npz", f"{DATA}/_pre-rerun/l9_storm_v12_this-session-prev.npz")

np.savez_compressed(f"{DATA}/l9_storm_v12.npz",
    lat=LAT, lon=LON,
    NPH=NPH,
    p_anom=p_anom,
    storm_track_density=storm_track_density,
    convective_index=convective_index,
    itcz_lat_month=itcz_lat_month.astype(np.float32),
    itcz_lat_month_ocean=itcz_lat_month_ocean.astype(np.float32),
    tc_genesis_potential=TC_genesis.astype(np.float32),
    warmest_month_sst=warmest_month_sst.astype(np.float32),
    monsoon_domain=monsoon_domain.astype(np.float32),
    _meta=np.array([f"L9 v13 storms: TC genesis {tc_frac:.2f}%, monsoon {monsoon_frac:.1f}%"]))
log(f"saved ({os.path.getsize(f'{DATA}/l9_storm_v12.npz')/1e6:.1f} MB)")

# Audit
fig, axes = plt.subplots(2, 1, figsize=(20, 12), dpi=90)
disp = np.where(ocean, warmest_month_sst, np.nan)
im0 = axes[0].imshow(disp, aspect='auto', cmap='RdYlBu_r', vmin=-5, vmax=30, extent=[0,360,-90,90])
plt.colorbar(im0, ax=axes[0], shrink=0.7, label="warmest-month SST (°C)")
# Overlay TC-favorable regions
axes[0].contour(TC_genesis.astype(int), levels=[0.5], colors='red', linewidths=1.5, extent=[0,360,-90,90])
axes[0].set_title(f"Warmest-month SST — TC genesis (red contour): {tc_frac:.1f}% of ocean")
disp2 = np.where(land, monsoon_domain.astype(float), np.nan)
im1 = axes[1].imshow(disp2, aspect='auto', cmap='Reds', vmin=0, vmax=1, extent=[0,360,-90,90])
axes[1].set_title(f"Monsoon domain: {monsoon_frac:.1f}% of land")
plt.tight_layout(); plt.savefig(f"{OUT}/audit_100_l9_storms.png", dpi=90); plt.close()

log(f"TOTAL {time.time()-t0:.1f}s")
print(f"=== L9 v13 DONE ===")
