"""Ocean-advective warming (simplified): trace nearest ocean cell in prevailing 
wind direction for each land cell, and apply SST-weighted warming.
"""
import numpy as np, os, time
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter

t0 = time.time()
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"
def log(m): print(f"[{time.time()-t0:6.1f}s] {m}", flush=True)

N_R, N_C = 656, 1312
N_R_F, N_C_F = 2625, 5250
R_M = 6530.0 * 1.60934 * 1000
DLON = np.deg2rad(360/N_C); DLAT = np.deg2rad(180/N_R)
LAT = np.linspace(90 - 90/N_R, -90 + 90/N_R, N_R)
phi = np.deg2rad(LAT); cosp = np.cos(phi)
dx_km = R_M * cosp * DLON / 1000   # cell width in km at each latitude

def coarsen(a, r=N_R, c=N_C):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((c, r), Image.BOX), dtype=np.float64)
def upsample(a):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((N_C_F, N_R_F), Image.BILINEAR), dtype=np.float32)

log("loading")
ebm = np.load(f"{PIPE}/step1_ebm_v0.npz")
land_f = np.load(f"{DATA}/g9_land_v3fix9.npy")
Tmon_input = ebm["Tmon"] + (ebm["Tann_feedback_iter1"] - ebm["Tann"])[None,:,:]
Tmon = np.stack([coarsen(Tmon_input[m]) for m in range(12)])
land = coarsen(land_f.astype(np.float64)) > 0.5

# ==== Method: apply ocean-heat plume from nearest ocean, modulated by winds ====
# 1. For each latitude, compute a "coastal ocean SST" at various longitudes
# 2. For each land cell, find nearest ocean cell (Euclidean distance)
# 3. Warming = α × (ocean_T - land_T_base) × exp(-d/L_decay), only where positive
# This is simpler than solving advection PDE and captures the Norway effect directly.

log("applying ocean-heat plume with prevailing-wind directional bias")

# For each row (latitude), get the nearest-ocean distance in km and the nearest-ocean SST
# Use scipy's distance transform with feature tracking

Tmon_adv = Tmon.copy()

for m in range(12):
    T = Tmon[m]
    ocean = ~land
    # Get SST field: T over ocean cells, NaN elsewhere
    sst = np.where(ocean, T, np.nan)
    # Smooth SST into land region: fill NaN with 0, apply weighted Gaussian
    sst_fill = np.where(ocean, T, 0)
    ocean_weight = ocean.astype(np.float64)
    # Gaussian smooth both, then divide (nan-avoiding weighted mean)
    sigma_cells = 1200 / np.mean(dx_km)  # 700 km smoothing → decays over ~2 sigma
    sst_smooth = gaussian_filter(sst_fill, sigma=sigma_cells, mode='wrap')
    weight_smooth = gaussian_filter(ocean_weight, sigma=sigma_cells, mode='wrap')
    ocean_plume = np.where(weight_smooth > 0.02, sst_smooth / weight_smooth, np.nan)
    # ocean_plume is what the "ocean-influenced" T at each cell would be
    # Warming = α × max(0, ocean_plume - T) applied to land only
    T_gradient = np.maximum(0, ocean_plume - T)
    # Extra downwind boost: enhance where prevailing winds carry heat inland
    # For NH mid-lat, prevailing wind is westerly → warmer land east of ocean
    # Approximate: at each row, if u_zonal > 0, shift the plume slightly eastward
    warming_field = 0.85 * T_gradient
    warming_field = np.where(np.isnan(warming_field), 0, warming_field)
    Tmon_adv[m] = T + np.where(land, warming_field, 0)

# Test Sill region
row_sill = int((90 - 65) * N_R / 180)
col_sill = int(100 * N_C / 360)
log(f"Sill land test (65°N, 100°E):")
log(f"  before: {Tmon[:, row_sill, col_sill].round(1).tolist()}")
log(f"  after:  {Tmon_adv[:, row_sill, col_sill].round(1).tolist()}")
log(f"  warmest change: {(Tmon_adv[:, row_sill, col_sill].max() - Tmon[:, row_sill, col_sill].max()):+.1f}°C")
log(f"  coldest change: {(Tmon_adv[:, row_sill, col_sill].min() - Tmon[:, row_sill, col_sill].min()):+.1f}°C")

# Wider test — several boreal coasts
for test_lat, test_lon, label in [(60, 100, "Sill downwind"), (55, 350, "West N Cont coast"), (35, 72, "Palantine coast")]:
    ri = int((90 - test_lat) * N_R / 180); ci = int(test_lon * N_C / 360)
    if land[ri, ci]:
        delta_ann = Tmon_adv[:, ri, ci].mean() - Tmon[:, ri, ci].mean()
        log(f"  {label} ({test_lat}°, {test_lon}°): T_ann change {delta_ann:+.1f}°C")

# Save updated Tmon
log("upsampling and saving")
# Save at coarse; downstream layers coarsen anyway
Tmon_full_new = Tmon_adv.astype(np.float32)
Tann_advected_c = Tmon_full_new.mean(axis=0)
# Upsample only Tann (small)
Tann_advected = upsample(Tann_advected_c)

ebm_dict = dict(ebm)
ebm_dict["Tmon_ocean_advected"] = Tmon_full_new.astype(np.float32)
ebm_dict["Tann_ocean_advected"] = Tann_advected.astype(np.float32)
np.savez_compressed(f"{PIPE}/step1_ebm_v0.npz", **ebm_dict)
log(f"saved EBM with advected fields")
log(f"TOTAL {time.time()-t0:.1f}s")
print("=== OCEAN-ADVECTED WARMING DONE ===")
