"""L8 v13: Hydrology from L3 topography + L6 precipitation.

Physics:
  1. Local runoff from Budyko-Fu: Q = P × (1 - φ(P/PET))
     where PET ~ 25 W/m² × T factor, φ is aridity-index dependent
  2. D8 flow routing on L3 elev accumulates runoff downstream
  3. Endorheic detection: closed basins that don't reach ocean
  4. Rivers: cells with accumulated discharge above threshold
  5. Lakes/playas/deltas from spatial structure
"""
import numpy as np, os, time
from PIL import Image
from scipy import ndimage as ndi
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

t0 = time.time()
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"
OUT = f"{PIPE}/l4_intermediates"
def log(m): print(f"[{time.time()-t0:6.1f}s] {m}", flush=True)

# ==== Load L3 topo + L6 precip ==== (compute on coarse for D8 routing)
N_ROWS, N_COLS = 656, 1312
N_ROWS_F, N_COLS_F = 2625, 5250
R_M = 6530.0 * 1.60934 * 1000
LAT = np.linspace(90 - 90/N_ROWS, -90 + 90/N_ROWS, N_ROWS)
LAT_F = np.linspace(90 - 90/N_ROWS_F, -90 + 90/N_ROWS_F, N_ROWS_F)
phi = np.deg2rad(LAT); cosp = np.cos(phi)

def coarsen(a):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((N_COLS, N_ROWS), Image.BOX), dtype=np.float64)
def upsample(a):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((N_COLS_F, N_ROWS_F), Image.BILINEAR), dtype=np.float32)

log("loading")
land_f = np.load(f"{DATA}/g9_land_v3fix9.npy")
elev_f = np.load(f"{DATA}/g9_elev_v3fix9.npy")
masks = np.load(f"{DATA}/g9_masks_v3fix9.npz")
land = coarsen(land_f.astype(np.float64)) > 0.5
elev = coarsen(elev_f.astype(np.float64)) * 0.3048   # m
lake = coarsen(masks["lake"].astype(np.float64)) > 0.3
l6 = np.load(f"{DATA}/l6_precip_v12.npz")
Pann_f = l6["Pann"]
Pann = coarsen(Pann_f.astype(np.float64))    # mm/yr on coarse

# ebm T for aridity (PET)
ebm = np.load(f"{PIPE}/step1_ebm_v0.npz")
T_ann_f = ebm["Tann_ocean_advected"] if "Tann_ocean_advected" in ebm.files else ebm["Tann_feedback_iter1"]
T_ann = coarsen(T_ann_f.astype(np.float64))

log(f"grid {N_ROWS}x{N_COLS}, land {land.mean():.3f}")

# ==== Budyko-Fu runoff ====
# PET (potential evapotranspiration) parametric: PET_mm_yr = 100 + 45*T_ann + 10*max(0, T-20)^1.5
PET = np.where(land, 100 + 45 * np.clip(T_ann, -20, 40) + 10 * np.maximum(0, T_ann - 20)**1.5, 0)
PET = np.maximum(PET, 50)
# Budyko-Fu aridity index Φ = PET/P; runoff fraction Q/P = 1 - (1 + (PET/P)^w)^(1/w) + PET/P × ((...)^(-1/w))
# Simplified: Q/P = 1 - Φ/(1+Φ) if wet, else 0
phi_arid = np.where(Pann > 10, PET/Pann, 100)
runoff_frac = np.where(Pann > 10, np.clip(1 - phi_arid/(1+phi_arid)**1.2, 0, 0.7), 0)
runoff_mm = runoff_frac * Pann
log(f"runoff distribution (land): mean {runoff_mm[land].mean():.0f}, p50 {np.percentile(runoff_mm[land],50):.0f}, p90 {np.percentile(runoff_mm[land],90):.0f} mm/yr")

# Convert to volume per cell: runoff_m3 = runoff_mm/1000 × cell_area_m2
dx_m = R_M * cosp[:, None] * (2*np.pi/N_COLS)
dy_m = R_M * (np.pi/N_ROWS)
cell_area = dx_m * dy_m
Q_local_m3_s = runoff_mm/1000 * cell_area / 3.15e7   # mm/yr to m^3/s

# ==== D8 flow routing ====
log("D8 routing")
# For each land cell find lowest neighbor and route Q accumulated downstream
h = elev.copy()
# Ocean cells: set elev to very low so runoff exits
h_route = np.where(land, elev, -10000)

# Precompute D8 destination for each cell — no lat wrap (only lon wraps)
offsets = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
# For lat-direction wrap, set edge rows to +inf so they can't be downstream
neighbor_h = np.stack([np.roll(np.roll(h_route, di, axis=0), dj, axis=1) for di,dj in offsets])
for k, (di, dj) in enumerate(offsets):
    if di == -1:
        neighbor_h[k, 0, :] = 1e10   # top row can't have neighbor to north
    elif di == 1:
        neighbor_h[k, -1, :] = 1e10  # bottom row can't have neighbor to south
min_idx = np.argmin(neighbor_h, axis=0)
min_h = np.min(neighbor_h, axis=0)
routes_out = (min_h < h_route) & land   # only land cells can route
# Ocean cells absorb (represent flow exit)

# Build 1D order: process cells from HIGH to LOW elevation
land_idx = np.where(land.ravel())[0]
elev_flat = elev.ravel()
order = land_idx[np.argsort(-elev_flat[land_idx])]

# Convert destination indices for each cell
di_arr = np.array([o[0] for o in offsets])
dj_arr = np.array([o[1] for o in offsets])
dst_di = di_arr[min_idx]  # (N_ROWS, N_COLS)
dst_dj = dj_arr[min_idx]

# Wrap longitude
def dst_flat_idx(i, j):
    ni = np.clip(i + dst_di[i,j], 0, N_ROWS-1)
    nj = (j + dst_dj[i,j]) % N_COLS
    return ni * N_COLS + nj

# Accumulate
discharge_flat = Q_local_m3_s.ravel().copy()
routes_out_flat = routes_out.ravel()
log(f"routing {len(order)} land cells from high to low elevation")
count = 0
for flat_i in order:
    i = flat_i // N_COLS
    j = flat_i % N_COLS
    if not routes_out_flat[flat_i]:
        continue
    d_flat = dst_flat_idx(i, j)
    discharge_flat[d_flat] += discharge_flat[flat_i]
    count += 1
    if count % 100000 == 0:
        log(f"  routed {count}/{len(order)}")

discharge = discharge_flat.reshape(N_ROWS, N_COLS)
log(f"discharge distribution: max {discharge.max():.0f} m³/s")

# Endorheic: cells with no downstream lower neighbor (or ocean)
is_local_min = ~routes_out & land
endorheic_seed = is_local_min
# Basin fill: for each ocean-connected cell mark as exorheic
# Simple: cells that route to ocean are exorheic; local minima on land are endorheic
# Basin labels: use ndi.label on the routes_out mask, then check if each label ever reaches ocean
# For a full endorheic detection, need to trace routes → this is complex.
# Simplification: cells that are local minima on land = endorheic sinks
endorheic_frac = 100 * float(endorheic_seed.sum() / land.sum())
log(f"endorheic seed fraction (local mins on land): {endorheic_frac:.1f}% (canon 4.5%)")

# ==== Rivers, lakes, deltas ==== 
# Rivers: cells with discharge > threshold (5 m³/s = small river; canon uses discharge-weighted)
river_flag = np.where(discharge > 5, np.log10(np.clip(discharge, 1, None)).astype(np.int32), 0)
river_flag = np.clip(river_flag, 0, 5)   # 5-level scale
# Deltas: river mouths (river cells adjacent to ocean)
ocean_neigh = ndi.binary_dilation(~land) & land
deltas = (river_flag >= 3) & ocean_neigh
# Floodplains: cells adjacent to major rivers on flat terrain
h_grad = np.sqrt(np.gradient(elev, axis=0)**2 + np.gradient(elev, axis=1)**2)
floodplain = (river_flag >= 3) & (h_grad < 5)   # major river + flat
# Basins: use ndi.label on endorheic seeds' catchments (approximation: label local-min upstream sets)
basins_lbl = ndi.label(land & ~endorheic_seed)[0]

log(f"rivers: {(river_flag>0).sum()} cells; deltas: {deltas.sum()}; floodplain: {floodplain.sum()}")

# Playa detection: endorheic + arid
playa = endorheic_seed & (Pann < 400)

# ==== Save & upsample ====
log("upsampling and saving")
Pann_land = Pann_f.copy()
# Backup old L8
if not os.path.exists(f"{DATA}/_pre-rerun/l8_hydro_v12_this-session-prev.npz"):
    import shutil; shutil.copy(f"{DATA}/l8_hydro_v12.npz", f"{DATA}/_pre-rerun/l8_hydro_v12_this-session-prev.npz")

discharge_f = upsample(discharge.astype(np.float32))
rivers_f = upsample(river_flag.astype(np.float32)).astype(np.int32)
deltas_f = upsample(deltas.astype(np.float32)) > 0.3
floodplain_f = upsample(floodplain.astype(np.float32)) > 0.3
endorheic_f = upsample(endorheic_seed.astype(np.float32)) > 0.3
lakes_f = upsample(lake.astype(np.float32)) > 0.3
playa_f = upsample(playa.astype(np.float32)) > 0.3
basins_f = upsample(basins_lbl.astype(np.float32)).astype(np.int32)

np.savez_compressed(f"{DATA}/l8_hydro_v12.npz",
    discharge=discharge_f, discharge_lossaware=discharge_f * 0.8,
    rivers=rivers_f, basins=basins_f,
    lakes=lakes_f, playa=playa_f, deltas=deltas_f, floodplain=floodplain_f,
    endorheic=endorheic_f, PET=upsample(PET.astype(np.float32)),
    runoff_mm=upsample(runoff_mm.astype(np.float32)),
    lat=LAT_F, lon=np.linspace(360/N_COLS_F/2, 360-360/N_COLS_F/2, N_COLS_F),
    _meta=np.array([f"L8 v13 D8+Budyko-Fu, endorheic seed fraction {endorheic_frac:.1f}% (canon 4.5%)"]))
log(f"saved ({os.path.getsize(f'{DATA}/l8_hydro_v12.npz')/1e6:.1f} MB)")

# Audit
fig, ax = plt.subplots(figsize=(20, 10), dpi=100)
disp = np.where(land_f, np.log10(np.clip(discharge_f, 1, None)), np.nan)
im = ax.imshow(disp, aspect='auto', cmap='Blues', vmin=1, vmax=5, extent=[0,360,-90,90])
plt.colorbar(im, ax=ax, shrink=0.7, label="log10 discharge (m³/s)")
ax.set_title(f"L8 v13 River discharge — max {discharge_f.max():.0f} m³/s, endorheic {endorheic_frac:.1f}% (canon 4.5%)")
plt.tight_layout(); plt.savefig(f"{OUT}/audit_90_l8_hydro.png", dpi=100); plt.close()

log(f"TOTAL {time.time()-t0:.1f}s")
print(f"=== L8 v13 DONE ===")
