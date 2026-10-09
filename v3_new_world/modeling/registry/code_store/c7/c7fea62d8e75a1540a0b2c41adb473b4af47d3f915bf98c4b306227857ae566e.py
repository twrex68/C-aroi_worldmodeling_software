"""Fix drift-flag #1: continental interiors need real summer heating.

Root cause: EBM cool summers at high lat cause D→E flip. Ocean advection warms
COLDEST month +8°C but WARMEST only +1°C because ocean at 65°N in summer is only
~0°C. Real physics: continents heat faster than oceans in summer due to lower
heat capacity. Real Siberia at 60°N in July is 15-25°C, our model gives +2°C.

Fix: after ocean-plume warming (script 16), add insolation × continentality
summer amplification. Boosts warmest-month T on continental interiors specifically.
"""
import numpy as np, os, time
from PIL import Image

t0 = time.time()
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"
def log(m): print(f"[{time.time()-t0:6.1f}s] {m}", flush=True)

N_R, N_C = 656, 1312
N_R_F, N_C_F = 2625, 5250

def coarsen(a, r=N_R, c=N_C):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((c, r), Image.BOX), dtype=np.float64)
def upsample(a):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((N_C_F, N_R_F), Image.BILINEAR), dtype=np.float32)

log("loading")
ebm = np.load(f"{PIPE}/step1_ebm_v0.npz")
land_f = np.load(f"{DATA}/g9_land_v3fix9.npy")
# Start from the ocean-advected Tmon (script 16 output)
Tmon_start_raw = ebm["Tmon_ocean_advected"].astype(np.float64)
if Tmon_start_raw.shape[1] == N_R:  # already coarse
    Tmon = Tmon_start_raw.copy()
    Tmon_start = Tmon_start_raw   # for test indexing
else:
    Tmon_start = Tmon_start_raw
    Tmon = np.stack([coarsen(Tmon_start_raw[m]) for m in range(12)])
cont_factor = ebm["cont_factor"].astype(np.float64)
cont = coarsen(cont_factor)
land = coarsen(land_f.astype(np.float64)) > 0.5

LAT = np.linspace(90 - 90/N_R, -90 + 90/N_R, N_R)
AXIAL_TILT_RAD = np.deg2rad(23.5)

log(f"Tmon starting range: [{Tmon.min():.1f}, {Tmon.max():.1f}] °C")

# ==== Continental summer heating ====
# For each month, compute solar declination (subsolar latitude)
# Insolation factor at each lat = max(0, cos(lat - solar_decl))
# Applied only over land, weighted by continentality
# Amplitude: up to +12°C on maximal continental interior at solar peak (~60°N/S)

log("applying continental summer heating")
# ITCZ position by month (used for solar decl proxy): ±17°
# Actually use more accurate: solar decl at each month
# Days per month at Cëaroi's 365.25 day year
day_per_month = 365.25 / 12
for m in range(12):
    # Day-of-year at midpoint of month
    doy = (m + 0.5) * day_per_month
    solar_decl_rad = AXIAL_TILT_RAD * np.sin(2*np.pi * (doy - 80)/365.25)
    solar_decl_deg = np.degrees(solar_decl_rad)
    
    # Solar zenith at noon: |lat - solar_decl|
    zenith_deg = np.abs(LAT - solar_decl_deg)
    # Insolation ~ cos(zenith), 0 for zenith >= 90 (sun below horizon)
    insolation = np.where(zenith_deg < 90, np.cos(np.deg2rad(zenith_deg)), 0)
    # Weight: peak at high-latitude summer where sun is up but at low angle for long hours
    # Also weight by continentality
    continental_boost = 60.0 * insolation[:, None] * cont * land   # tuned so continental interiors reach Earth-like Siberia summer ~15-20°C  # up to +14°C
    Tmon[m] += continental_boost

Tmon = np.clip(Tmon, -75, 55)  # physical bounds
log(f"Tmon after continental summer heating (capped): [{Tmon.min():.1f}, {Tmon.max():.1f}] °C")

# Check test locations
tests = [
    (60, 105, "Sill downwind interior"),
    (65, 100, "Sill land"),
    (55, 60, "Lishan interior mid-lat"),
    (30, 40, "subtropical interior"),
    (35, 72, "Palantine coast (should barely change)"),
    (-50, 40, "SH subpolar continent"),
]
for tlat, tlon, label in tests:
    ri = int((90 - tlat) * N_R / 180); ci = int(tlon * N_C / 360)
    if land[ri, ci]:
        if Tmon_start.shape[1] == N_R:
            old_range = Tmon_start[:, ri, ci]
        else:
            old_range = Tmon_start[:, int((90-tlat)*N_R_F/180), int(tlon*N_C_F/360)]
        new_range = Tmon[:, ri, ci]
        log(f"  {label} ({tlat}°, {tlon}°): T_warm {old_range.max():.1f}→{new_range.max():.1f}°C, T_cold {old_range.min():.1f}→{new_range.min():.1f}°C")

# Save updated Tmon
log("upsampling and saving")
# Save at coarse
Tmon_new_full = Tmon.astype(np.float32)
Tann_new_c = Tmon_new_full.mean(axis=0)
Tann_new = upsample(Tann_new_c)

ebm_dict = dict(ebm)
ebm_dict["Tmon_ocean_advected"] = Tmon_new_full.astype(np.float32)  # overwrite
ebm_dict["Tann_ocean_advected"] = Tann_new.astype(np.float32)
np.savez_compressed(f"{PIPE}/step1_ebm_v0.npz", **ebm_dict)
log(f"saved (EBM now with continental summer heating baked into Tmon_ocean_advected)")

log(f"TOTAL {time.time()-t0:.1f}s")
print("=== CONTINENTAL SUMMER HEATING DONE ===")
