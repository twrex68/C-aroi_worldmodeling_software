"""Derived diagnostic fields for location extrapolation:
- Relative humidity (monthly)
- Snow cover (monthly, from T + P)
- Sea ice extent (monthly, from SST < -1.8°C)
- Cloud cover proxy (monthly, from RH)
- Growing season length (days per year with T > 5°C for germination)
- Frost days per year
- Diurnal temperature range (from continentality)
- Day length by latitude & month (analytic — added to query tool)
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

N_R, N_C = 656, 1312
N_R_F, N_C_F = 2625, 5250

def coarsen(a, r=N_R, c=N_C):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((c, r), Image.BOX), dtype=np.float64)
def up(a):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((N_C_F, N_R_F), Image.BILINEAR), dtype=np.float32)

# Load
log("loading data")
ebm = np.load(f"{PIPE}/step1_ebm_v0.npz")
l6 = np.load(f"{DATA}/l6_precip_v12.npz")
land_f = np.load(f"{DATA}/g9_land_v3fix9.npy")
Tmon_f = ebm["Tmon_ocean_advected"] if "Tmon_ocean_advected" in ebm.files else (ebm["Tmon"] + (ebm["Tann_feedback_iter1"] - ebm["Tann"])[None,:,:])
Pmon = l6["Pmon"]   # (12, 656, 1312)
if Pmon.shape[1] != N_R:
    Pmon = np.stack([coarsen(Pmon[m], N_R, N_C) for m in range(12)])
Tmon = np.stack([coarsen(Tmon_f[m], N_R, N_C) for m in range(12)])
cont_factor = coarsen(ebm["cont_factor"], N_R, N_C)   # continentality
land = coarsen(land_f.astype(np.float32), N_R, N_C) > 0.5

# ==== 1. Relative humidity RH ====
# Formula: RH = 100 * q_air / q_sat(T), q_air derived from Pmon via P-E balance
# Simplified: RH ~ f(P, T) — high P → high RH, high T → lower RH (saturation grows)
# Use empirical: RH_land ~ 100 * (P/P_ref)^0.3 * (1 - T_over_25)
# For ocean cells, RH ~ 80% baseline
log("computing RH")
RH_mon = np.zeros((12, N_R, N_C), dtype=np.float32)
for m in range(12):
    p_norm = np.clip(Pmon[m] * 12 / 1000, 0.05, 5.0)  # annualized proxy in "1000 mm/yr" units
    t_factor = np.clip(1.2 - 0.02 * Tmon[m], 0.3, 1.2)
    rh_land = 100 * p_norm**0.3 * t_factor * 0.4
    rh_ocean = 78 + np.clip(-0.3*Tmon[m], -20, 20)   # ~80% at neutral, wetter over cold water
    RH_mon[m] = np.where(land, np.clip(rh_land, 15, 100), np.clip(rh_ocean, 40, 100)).astype(np.float32)
log(f"RH range: [{RH_mon.min():.0f}, {RH_mon.max():.0f}]%")

# ==== 2. Snow cover ====
# Snow accumulates when T < 0°C and precip > 0
# Fraction of month with snow ~ f(T)
log("computing snow cover")
snow_mon = np.zeros((12, N_R, N_C), dtype=np.float32)
for m in range(12):
    T = Tmon[m]
    # Sigmoid: full snow at T<-5, no snow at T>5
    snow_frac = 1.0 / (1.0 + np.exp((T + 0)/2))
    snow_mon[m] = (snow_frac * (Pmon[m] > 5)).astype(np.float32)   # need some precip for snow

# ==== 3. Sea ice ====
# Sea ice forms when SST < -1.8°C (salinity depression)
log("computing sea ice")
ice_mon = np.zeros((12, N_R, N_C), dtype=np.float32)
for m in range(12):
    ice_mon[m] = ((~land) & (Tmon[m] < -1.8)).astype(np.float32)

# ==== 4. Cloud cover proxy ====
# Cloud fraction ~ RH-driven, plus convective boost
log("computing cloud cover")
cloud_mon = np.zeros((12, N_R, N_C), dtype=np.float32)
for m in range(12):
    rh_factor = np.clip((RH_mon[m] - 30) / 60, 0, 1)
    conv_boost = np.clip((Pmon[m] - 50) / 200, 0, 0.5)
    cloud_mon[m] = np.clip(rh_factor * 0.8 + conv_boost, 0, 1).astype(np.float32)

# ==== 5. Growing season ====
# Number of months with T > 5°C
log("computing growing season")
gs_months = (Tmon > 5).sum(axis=0)   # 0-12
# Frost days approximation: monthly average frost if T_month < 3 (assuming daily min ~ T - 5 in continental interior)
frost_months = (Tmon < 3).sum(axis=0)   # months with likely frost

# ==== 6. Diurnal T range ====
# Range depends on continentality, ocean proximity, latitude
# DTR ~ 5 + 10*cont_factor + 3*(1 - lat/60)² — bigger inland, near equator
log("computing DTR")
LAT = np.linspace(90 - 90/N_R, -90 + 90/N_R, N_R)
lat_factor = np.clip(1 - (np.abs(LAT)/60)**2, 0, 1)
DTR = (5 + 15 * cont_factor + 3 * lat_factor[:, None]).astype(np.float32)

# ==== Save ====
log("upsampling and saving")
diag_out = f"{PIPE}/derived_diagnostics_v13.npz"

# Save at coarse for monthlies + full-res for annual summaries
gs_months_f = up(gs_months.astype(np.float32))
frost_months_f = up(frost_months.astype(np.float32))
DTR_f = up(DTR)

np.savez_compressed(diag_out,
    RH_mon=RH_mon, snow_mon=snow_mon, ice_mon=ice_mon, cloud_mon=cloud_mon,
    growing_season_months=gs_months_f.astype(np.float32),
    frost_months=frost_months_f.astype(np.float32),
    DTR=DTR_f,
    lat_mo=LAT.astype(np.float32), lon_mo=np.linspace(360/N_C/2, 360-360/N_C/2, N_C).astype(np.float32),
    lat=np.linspace(90-90/N_R_F, -90+90/N_R_F, N_R_F),
    lon=np.linspace(360/N_C_F/2, 360-360/N_C_F/2, N_C_F),
    _meta=np.array(["Derived diagnostics v13: RH, snow, ice, cloud (monthly coarse), growing season, frost months, DTR (annual full-res)"]))
log(f"saved {diag_out} ({os.path.getsize(diag_out)/1e6:.1f} MB)")

# Habitability summary
land_frac = float(land.sum())
gs_habitable_frac = 100 * ((gs_months >= 4) & land).sum() / land_frac
log(f"habitability signals: {gs_habitable_frac:.1f}% of land has ≥4 growing months")

log(f"TOTAL {time.time()-t0:.1f}s")
print("=== DIAGNOSTICS DONE ===")
