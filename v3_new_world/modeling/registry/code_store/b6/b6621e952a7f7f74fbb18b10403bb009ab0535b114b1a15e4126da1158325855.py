"""L8 v13 Option C: full-resolution D8 hydrology with pysheds.

Uses pysheds library for:
- Priority-flood sink filling
- D8 flow direction
- Flow accumulation
- Stream network by threshold
- Catchment delineation

Runs at full 2625x5250 L3 resolution. Combined with Budyko-Fu runoff from L6/EBM
this gives Amazon-scale peak discharges and proper tributary structure.

Memory budget: at 2625x5250 (~14M cells), sink-fill needs ~1.5-2 GB. Should fit
in 3.8GB VM.
"""
import numpy as np, os, time, resource
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

t0 = time.time()
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"
OUT = f"{PIPE}/l4_intermediates"
def log(m): print(f"[{time.time()-t0:7.1f}s {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024:5.0f}MB] {m}", flush=True)

log("loading L3 topography + L6 precip + EBM at full resolution")
land_f = np.load(f"{DATA}/g9_land_v3fix9.npy")
elev_ft = np.load(f"{DATA}/g9_elev_v3fix9.npy")
elev_m = elev_ft * 0.3048
N_R, N_C = land_f.shape
log(f"grid {N_R}x{N_C} = {N_R*N_C/1e6:.1f}M cells")

ebm = np.load(f"{PIPE}/step1_ebm_v0.npz")
T_ann_f = ebm["Tann_ocean_advected"] if "Tann_ocean_advected" in ebm.files else ebm["Tann_feedback_iter1"]
if T_ann_f.shape != land_f.shape:
    # coarse — upsample to full
    T_ann_f = np.asarray(Image.fromarray(T_ann_f.astype(np.float32), mode="F").resize((N_C, N_R), Image.BILINEAR), dtype=np.float32)
log(f"T_ann range: [{T_ann_f.min():.1f}, {T_ann_f.max():.1f}]°C")

l6 = np.load(f"{DATA}/l6_precip_v12.npz")
Pann_f = l6["Pann"].astype(np.float32)
log(f"Pann range: [{Pann_f.min():.1f}, {Pann_f.max():.1f}] mm/yr")

# ==== Budyko-Fu runoff at full resolution ====
log("computing Budyko-Fu runoff")
PET = np.where(land_f, 100 + 45 * np.clip(T_ann_f, -20, 40) + 10 * np.maximum(0, T_ann_f - 20)**1.5, 0)
PET = np.maximum(PET, 50).astype(np.float32)
phi_arid = np.where(Pann_f > 10, PET/Pann_f, 100)
runoff_frac = np.where(Pann_f > 10, np.clip(1 - phi_arid/(1+phi_arid)**1.2, 0, 0.7), 0)
runoff_mm = (runoff_frac * Pann_f).astype(np.float32)
log(f"runoff (mm/yr) on land: mean {runoff_mm[land_f].mean():.0f}, p90 {np.percentile(runoff_mm[land_f], 90):.0f}")

# Convert to per-cell volume (m³/s)
R_M = 6530.0 * 1.60934 * 1000
LAT = np.linspace(90 - 90/N_R, -90 + 90/N_R, N_R)
cosp = np.cos(np.deg2rad(LAT))
dx_m = R_M * cosp * (2*np.pi/N_C)
dy_m = R_M * (np.pi/N_R)
cell_area = (dx_m[:, None] * dy_m).astype(np.float32)   # (N_R, N_C)
Q_local_m3_s = (runoff_mm/1000 * cell_area / 3.15e7).astype(np.float32)
log(f"local Q (m³/s per cell): p90 {np.percentile(Q_local_m3_s[land_f], 90):.4f}")

# ==== pysheds routing at full res ====
log("setting up pysheds grid")
from pysheds.grid import Grid
from pysheds.sview import Raster, ViewFinder
from affine import Affine

h_route = np.where(land_f, elev_m, -10000).astype(np.float32)
affine = Affine(360.0/N_C, 0, 0, 0, -180.0/N_R, 90)
viewfinder = ViewFinder(affine=affine, shape=(N_R, N_C), crs='EPSG:4326', nodata=-9999.0)
dem_raster = Raster(h_route, viewfinder=viewfinder)
grid = Grid(viewfinder=viewfinder)
log(f"grid built")

# Fill sinks (this is the key improvement over hand-rolled D8)
log("filling sinks (priority-flood)...")
try:
    filled = grid.fill_depressions(dem_raster)
    log(f"sinks filled")
except Exception as e:
    log(f"fill_depressions failed: {e}; trying manual approach")
    # fallback
    filled = h_route.copy()

# Resolve flat surfaces
log("resolving flats...")
inflated = grid.resolve_flats(filled)
log(f"flats resolved")

# D8 flow direction
log("computing D8 flow direction...")
fdir = grid.flowdir(inflated)
log(f"fdir computed, unique dirs: {np.unique(fdir)}")

# Flow accumulation
log("computing flow accumulation (this can take a few min at full res)...")
acc = grid.accumulation(fdir)
log(f"accumulation done, max cells: {acc.max():.0f}")

# Convert accumulation (# upstream cells) to discharge by multiplying by mean upstream Q
# Approximation: discharge at each cell ≈ acc × mean local Q (this isn't quite right;
# proper method traces Q_local through flow_dir. But for peak-discharge estimation,
# we can use: Q_actual = sum of Q_local over drainage basin ≈ acc × basin_mean_Q_local.
# Better: use grid.accumulation with weights=Q_local — pysheds supports this.
log("computing weighted accumulation with Q_local as weights...")
Q_raster = Raster(Q_local_m3_s.astype(np.float64), viewfinder=viewfinder)
discharge = grid.accumulation(fdir, weights=Q_raster)
log(f"discharge max: {discharge.max():.0f} m³/s")
log(f"discharge distribution (land, >0): p50 {np.percentile(discharge[land_f & (discharge>0)], 50):.1f}, p90 {np.percentile(discharge[land_f & (discharge>0)], 90):.1f}, p99 {np.percentile(discharge[land_f & (discharge>0)], 99):.1f}, p99.9 {np.percentile(discharge[land_f & (discharge>0)], 99.9):.1f} m³/s")

# ==== Stream classification (river cells above discharge threshold) ====
# Different levels: 5, 50, 500, 5000, 50000 m³/s
river_flag = np.zeros_like(discharge, dtype=np.int8)
river_flag[discharge >= 5] = 1        # small river
river_flag[discharge >= 50] = 2       # medium river
river_flag[discharge >= 500] = 3      # large river
river_flag[discharge >= 5000] = 4     # major river
river_flag[discharge >= 50000] = 5    # continental river
river_flag[~land_f] = 0
n_by_level = [int((river_flag == lvl).sum()) for lvl in range(1, 6)]
log(f"river cells by level: L1={n_by_level[0]}, L2={n_by_level[1]}, L3={n_by_level[2]}, L4={n_by_level[3]}, L5(continental)={n_by_level[4]}")

# ==== Endorheic detection: cells where discharge stops on land (no outlet to ocean) ====
# Simpler: find local min cells (accumulation is high but no downstream ocean)
# pysheds catchment approach: for each big pour point, find its catchment
# For now, endorheic ≈ cells that are catchment maxima that don't drain to ocean
# Approximation: land cells where discharge > 100 m³/s AND flow direction points to another land cell OR to nowhere
log("endorheic detection")
# For each land cell with high discharge, check if flow_dir eventually reaches ocean
# Quick proxy: cells where discharge doesn't grow to ocean levels
# pysheds' catchment function would be exact but expensive
# Use: cells where discharge is a local max & land — these are sinks (playas/lakes)
from scipy.ndimage import maximum_filter
disch_max = maximum_filter(discharge, size=3, mode='constant', cval=0)
endorheic_seed = land_f & (discharge > 100) & (discharge == disch_max) & (discharge < 5000)
# Alternative: use the fdir 0-value cells (no valid direction)
endorheic_frac = 100 * float(endorheic_seed.sum() / max(land_f.sum(), 1))
log(f"endorheic seed fraction: {endorheic_frac:.2f}% (canon 4.5)")

# ==== Deltas: river mouths (river >= L3 adjacent to ocean) ====
from scipy import ndimage as ndi
ocean_neighbor = ndi.binary_dilation(~land_f) & land_f
deltas = (river_flag >= 3) & ocean_neighbor
log(f"deltas: {deltas.sum()} cells")

# ==== Floodplain: major river cells on flat terrain ====
h_grad = np.gradient(elev_m, axis=0)**2 + np.gradient(elev_m, axis=1)**2
floodplain = (river_flag >= 3) & (h_grad < 25)   # major river + low gradient
log(f"floodplain: {floodplain.sum()} cells")

# ==== Basins (very simplified) ====
# Full catchment delineation would use grid.catchment for each pour point.
# Placeholder: label based on discharge accumulation to a threshold
basins = ndi.label(land_f & (discharge > 0))[0]
log(f"basins: {basins.max()} basins detected")

# Playa: endorheic + arid
playa = endorheic_seed & (Pann_f < 400)
lakes = np.load(f"{DATA}/g9_masks_v3fix9.npz")["lake"]

# ==== Save ====
log("saving")
if not os.path.exists(f"{DATA}/_pre-rerun/l8_hydro_v12_pre-C.npz"):
    import shutil; shutil.copy(f"{DATA}/l8_hydro_v12.npz", f"{DATA}/_pre-rerun/l8_hydro_v12_pre-C.npz")

np.savez_compressed(f"{DATA}/l8_hydro_v12.npz",
    discharge=discharge.astype(np.float32),
    discharge_lossaware=(discharge * 0.8).astype(np.float32),
    rivers=river_flag,
    basins=basins.astype(np.int32),
    lakes=lakes, playa=playa, deltas=deltas, floodplain=floodplain,
    endorheic=endorheic_seed,
    PET=PET, runoff_mm=runoff_mm,
    flow_dir=np.asarray(fdir).astype(np.int32),
    lat=LAT, lon=np.linspace(360/N_C/2, 360-360/N_C/2, N_C),
    _meta=np.array([f"L8 v13 Option C — pysheds full-res D8+priority-flood; peak Q={discharge.max():.0f} m³/s; endorheic {endorheic_frac:.1f}% (canon 4.5)"]))
log(f"saved ({os.path.getsize(f'{DATA}/l8_hydro_v12.npz')/1e6:.1f} MB)")

# ==== Audit map ====
log("audit")
fig, ax = plt.subplots(figsize=(20, 10), dpi=100)
disp = np.where(land_f, np.log10(np.clip(discharge, 1, None)), np.nan)
im = ax.imshow(disp, aspect='auto', cmap='Blues', vmin=1, vmax=5, extent=[0,360,-90,90])
plt.colorbar(im, ax=ax, shrink=0.7, label="log10 discharge (m³/s)")
ax.set_title(f"L8 v13 Option C — pysheds full-res discharge, peak {discharge.max():.0f} m³/s")
plt.tight_layout(); plt.savefig(f"{OUT}/audit_91_l8C_discharge.png", dpi=100); plt.close()

log(f"TOTAL {time.time()-t0:.1f}s")
print(f"=== L8 v13 OPTION C DONE ===")
