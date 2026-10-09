"""Tier 1 items 13, 7, 2: trivial extractions.
1. Air pressure at surface (recompute from L5)
2. Monthly diurnal T range (from continentality + monthly insolation)
3. Upsample monthly weather fields to full 2625x5250 for query resolution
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

N_R_F, N_C_F = 2625, 5250
N_R_C, N_C_C = 656, 1312

def upsample(a, r=N_R_F, c=N_C_F):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((c, r), Image.BILINEAR), dtype=np.float32)

# ==== 1. AIR PRESSURE AT SURFACE ====
log("=== Item 13: surface pressure ===")
# Compute from L5 monthly EBM Tmon + zonal-mean profile (same as script 10)
ebm = np.load(f"{PIPE}/step1_ebm_v0.npz")
Tmon = ebm["Tmon_ocean_advected"] if "Tmon_ocean_advected" in ebm.files else (ebm["Tmon"] + (ebm["Tann_feedback_iter1"] - ebm["Tann"])[None,:,:])
if Tmon.shape[1] == N_R_C:
    def coarsen(a): return a  # already coarse
    Tmon_c = Tmon.astype(np.float64)
else:
    Tmon_c = np.stack([np.asarray(Image.fromarray(Tmon[m].astype(np.float32), mode="F").resize((N_C_C, N_R_C), Image.BOX), dtype=np.float64) for m in range(12)])

RHO_A = 1.42; G_CE = 1.215 * 9.81; R_D = 287.0; H_ATM = 8000.0
LAT_C = np.linspace(90 - 90/N_R_C, -90 + 90/N_R_C, N_R_C)

def p_zonal_hPa(lat_deg):
    la = np.abs(lat_deg)
    p = np.zeros_like(lat_deg, dtype=np.float64)
    bp = [(0, -1.0), (10, 2.0), (25, 12.0), (40, 12.0), (55, -18.0), (70, -18.0), (90, -2.0)]
    for i in range(len(bp)-1):
        lo_l, lo_p = bp[i]; hi_l, hi_p = bp[i+1]
        mask = (la >= lo_l) & (la <= hi_l)
        p[mask] = lo_p + (hi_p - lo_p) * (la[mask] - lo_l)/(hi_l - lo_l)
    return p

ITCZ_month = 17.0 * np.sin(2*np.pi * (np.arange(12) - 3) / 12)
p_surf_mo = np.zeros((12, N_R_C, N_C_C), dtype=np.float32)
scale_thermal = 0.3
for m in range(12):
    T = Tmon_c[m]
    T_zonal = np.nanmean(T, axis=1)
    T_dev = np.clip(T - T_zonal[:, None], -20, 20)
    p_z = p_zonal_hPa(LAT_C.astype(np.float64) - ITCZ_month[m] * 0.3)   # approximate shift
    p_thermal_hPa = -RHO_A * H_ATM * G_CE / R_D * scale_thermal * T_dev / 100
    p_surf_mo[m] = (1013.25 + p_z[:, None] + p_thermal_hPa).astype(np.float32)
log(f"surface pressure (hPa) range: [{p_surf_mo.min():.0f}, {p_surf_mo.max():.0f}]")

# ==== 2. MONTHLY DIURNAL T RANGE ====
log("=== Item 7: monthly DTR ===")
# DTR depends on: cloud cover (more clouds = less swing), continentality, insolation
cont_factor_f = ebm["cont_factor"].astype(np.float32)   # 0-1 full-res
cont_factor_c = np.asarray(Image.fromarray(cont_factor_f, mode="F").resize((N_C_C, N_R_C), Image.BOX), dtype=np.float64)
diag = np.load(f"{PIPE}/derived_diagnostics_v13.npz")
cloud_mon = diag["cloud_mon"]   # coarse 656x1312, 0-1

# DTR = base + amp_continental * cont * (1-cloud) * insolation_factor
AXIAL = 23.5
DTR_mon = np.zeros((12, N_R_C, N_C_C), dtype=np.float32)
for m in range(12):
    doy = (m + 0.5) * 365.25/12
    decl_deg = AXIAL * np.sin(2*np.pi * (doy - 80)/365.25)
    zenith = np.abs(LAT_C - decl_deg)
    insol = np.where(zenith < 90, np.cos(np.deg2rad(zenith)), 0)
    DTR = 4 + 18 * cont_factor_c * (1 - cloud_mon[m]) * insol[:, None]   # 4-22°C range
    # Ocean: lower DTR
    land_c = np.asarray(Image.fromarray(np.load(f"{DATA}/g9_land_v3fix9.npy").astype(np.float32), mode="F").resize((N_C_C, N_R_C), Image.BOX), dtype=np.float32) > 0.5
    DTR = np.where(land_c, DTR, 2 + 3 * (1 - cloud_mon[m]))
    DTR_mon[m] = DTR.astype(np.float32)
log(f"DTR_mon range: [{DTR_mon.min():.1f}, {DTR_mon.max():.1f}] °C")

# ==== 3. UPSAMPLE MONTHLY WEATHER FIELDS TO FULL RES ====
log("=== Item 2: monthly weather upsampled to full res ===")

# Storage strategy: keep monthly at COARSE 656×1312 (matches L5, L6 convention),
# save annuals at full res, plus interpolation happens in query tool as needed.
# Also save annual-mean of new fields at full res so location queries at annual scale work.

# Annual means of new fields (full res)
p_surf_ann = upsample(p_surf_mo.mean(axis=0))
DTR_ann_new = upsample(DTR_mon.mean(axis=0))

log("saving derived_diagnostics_v14.npz (coarse monthly + full-res annual)")
np.savez_compressed(f"{PIPE}/derived_diagnostics_v14.npz",
    # Coarse-res monthly (for seasonal queries)
    Tmon_coarse=Tmon_c.astype(np.float32),
    RH_mon=diag["RH_mon"],
    snow_mon=diag["snow_mon"],
    ice_mon=diag["ice_mon"],
    cloud_mon=diag["cloud_mon"],
    DTR_mon=DTR_mon,
    p_surface_mon_hPa=p_surf_mo,
    # Full-res annual (for direct queries)
    p_surface_ann_hPa=p_surf_ann,
    DTR_ann=DTR_ann_new,
    growing_season_months=diag["growing_season_months"],
    frost_months=diag["frost_months"],
    # Grids
    lat=np.linspace(90-90/N_R_F, -90+90/N_R_F, N_R_F).astype(np.float32),
    lon=np.linspace(360/N_C_F/2, 360-360/N_C_F/2, N_C_F).astype(np.float32),
    lat_mo=LAT_C.astype(np.float32),
    lon_mo=np.linspace(360/N_C_C/2, 360-360/N_C_C/2, N_C_C).astype(np.float32),
    _meta=np.array(["Derived diagnostics v14: adds surface pressure (Item 13), monthly DTR (Item 7). Monthly at coarse, annual at full res."]))
log(f"saved v14 diagnostics ({os.path.getsize(f'{PIPE}/derived_diagnostics_v14.npz')/1e6:.1f} MB)")

log(f"TOTAL {time.time()-t0:.1f}s")
print("=== TIER 1 items 13, 7, 2 DONE ===")
