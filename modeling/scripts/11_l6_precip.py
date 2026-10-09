"""L6 v13: Monthly precipitation via parametric zonal-mean + regional physics factors.

Rebuilt approach: rather than fully solving moisture PDE (produces unphysical
extremes), use canon-style parametric structure:

  P(x,y,mo) = P_base(lat) 
              × f_oceanicity(x,y,mo)      [distance-decay from upwind ocean]
              × f_orographic(x,y,mo)      [windward/lee based on wind × elev]
              × f_ITCZ(lat,mo)            [ITCZ enhancement in tropical band]
              × f_subsidence(lat,mo)      [subtropical suppression, seasonal]
              × f_lake_radiator(x,y)      [additive plume from lakes]

Calibrated to canon Pann=980.6 mm/yr land mean, with physically-bounded distribution.
"""
import numpy as np, os, time
from scipy.ndimage import gaussian_filter, distance_transform_edt
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

t0 = time.time()
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"
OUT = f"{PIPE}/l4_intermediates"
def log(m): print(f"[{time.time()-t0:6.1f}s] {m}", flush=True)

N_ROWS, N_COLS = 656, 1312
N_ROWS_F, N_COLS_F = 2625, 5250
R_M = 6530.0 * 1.60934 * 1000
LAT = np.linspace(90 - 90/N_ROWS, -90 + 90/N_ROWS, N_ROWS)
LON = np.linspace(360/N_COLS/2, 360 - 360/N_COLS/2, N_COLS)
LAT_F = np.linspace(90 - 90/N_ROWS_F, -90 + 90/N_ROWS_F, N_ROWS_F)
LON_F = np.linspace(360/N_COLS_F/2, 360 - 360/N_COLS_F/2, N_COLS_F)
phi = np.deg2rad(LAT); cosp = np.cos(phi)
DLAT = np.deg2rad(180/N_ROWS); DLON = np.deg2rad(360/N_COLS)

def coarsen(a):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((N_COLS, N_ROWS), Image.BOX), dtype=np.float64)
def upsample(a):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((N_COLS_F, N_ROWS_F), Image.BILINEAR), dtype=np.float32)

# Load
log("loading inputs")
land_f = np.load(f"{DATA}/g9_land_v3fix9.npy")
elev_f = np.load(f"{DATA}/g9_elev_v3fix9.npy")
masks = np.load(f"{DATA}/g9_masks_v3fix9.npz")
land = coarsen(land_f.astype(np.float64)) > 0.5
elev_m = coarsen(elev_f.astype(np.float64)) * 0.3048
ocean = ~land
lake = coarsen(masks["lake"].astype(np.float64)) > 0.3

ebm = np.load(f"{PIPE}/step1_ebm_v0.npz")
if "Tmon_ocean_advected" in ebm.files:
    Tmon_f = ebm["Tmon_ocean_advected"].astype(np.float64)
    print("Using Tmon_ocean_advected")
else:
    Tmon_f = ebm["Tmon"].astype(np.float64) + (ebm["Tann_feedback_iter1"] - ebm["Tann"]).astype(np.float64)[None,:,:]
Tmon = np.stack([coarsen(Tmon_f[m]) for m in range(12)])

wind = np.load(f"{PIPE}/step2_l5_winds_v0.npz")
tau_u_mo = wind["tau_u_mo"]; tau_v_mo = wind["tau_v_mo"]
if tau_u_mo.shape != (12, N_ROWS, N_COLS):
    tau_u_mo = np.stack([coarsen(tau_u_mo[m]) for m in range(12)])
    tau_v_mo = np.stack([coarsen(tau_v_mo[m]) for m in range(12)])
# Wind speed
RHO_A = 1.42; CD = 1.3e-3
u_mo = np.zeros_like(tau_u_mo, dtype=np.float32)
v_mo = np.zeros_like(tau_v_mo, dtype=np.float32)
for m in range(12):
    tm = np.sqrt(tau_u_mo[m]**2 + tau_v_mo[m]**2) + 1e-10
    U = np.sqrt(tm / (RHO_A * CD))
    u_mo[m] = U * tau_u_mo[m]/tm
    v_mo[m] = U * tau_v_mo[m]/tm
log("inputs loaded")

# ==== Parametric factors ====
CANON_PANN = 980.6
ITCZ_month = 17.0 * np.sin(2*np.pi * (np.arange(12) - 3) / 12)

# 1. P_base(lat): baseline zonal-mean precipitation, mm/yr
# Peak at ITCZ ~2500 mm, subtropical high ~200 mm, mid-lat ~800 mm, subpolar ~500 mm, polar ~200 mm
def p_zonal_baseline(lat_arr):
    la = np.abs(lat_arr)
    p = np.zeros_like(lat_arr, dtype=np.float64)
    # equatorial ITCZ high
    p += 2500 * np.exp(-(lat_arr/8.0)**2)
    # subtropical minimum (soft)
    p -= 350 * np.exp(-((la - 25)/8.0)**2)
    # mid-latitude storm track (much stronger for habitable D/C)
    p += 1500 * np.exp(-((la - 50)/16.0)**2)
    # subpolar wetness
    p += 400 * np.exp(-((la - 62)/10.0)**2)
    # baseline
    p += 500
    return np.clip(p, 50, 3500)

# 2. Oceanicity: distance-decay from ocean upwind
# Compute distance from each land cell to nearest UPWIND ocean cell
log("computing oceanicity")
oceanicity_mo = np.zeros((12, N_ROWS, N_COLS), dtype=np.float32)
d_coast_cells = distance_transform_edt(land)   # cells from coast
d_coast_km_typical = d_coast_cells * (R_M * cosp.mean() * DLON / 1000)  # rough
# oceanicity = exp(-dist/L), L = 2000 km
oceanicity_base = np.where(ocean, 1.0, 0.15 + 0.85 * np.exp(-d_coast_km_typical / 5000))
# Amplify with upwind directional flow — cheap approximation: months averaged
for m in range(12):
    oceanicity_mo[m] = oceanicity_base

# 3. Orographic: windward slope enhances, lee suppresses
# gradient of elev
h_topo = np.where(land, elev_m, 0)
dh_dx = (np.roll(h_topo, -1, axis=1) - np.roll(h_topo, 1, axis=1)) / (2*DLON * R_M * cosp[:, None])
dh_dy = np.zeros_like(h_topo)
dh_dy[1:-1] = -(h_topo[2:] - h_topo[:-2]) / (2*DLAT * R_M)
oro_mo = np.zeros((12, N_ROWS, N_COLS), dtype=np.float32)
for m in range(12):
    uplift = u_mo[m] * dh_dx + v_mo[m] * dh_dy   # m/s vertical
    uplift_cap = np.clip(uplift, -0.05, 0.05) / 0.05  # normalized [-1, 1]
    oro_mo[m] = np.where(land, 1.0 + 0.8 * uplift_cap, 1.0).astype(np.float32)
    oro_mo[m] = np.clip(oro_mo[m], 0.2, 2.0)

# 4. ITCZ enhancement
itcz_mo = np.zeros((12, N_ROWS, N_COLS), dtype=np.float32)
for m in range(12):
    itcz_dist = np.abs(LAT[:, None] - ITCZ_month[m])
    itcz_mo[m] = (1.0 + 1.5 * np.exp(-itcz_dist**2 / (2*6**2))).astype(np.float32)

# 5. Subsidence suppression (seasonally migrating per canon)
sub_mo = np.zeros((12, N_ROWS, N_COLS), dtype=np.float32)
for m in range(12):
    phi_sub_NH = 21.3 + ITCZ_month[m] * 0.3
    phi_sub_SH = -21.3 + ITCZ_month[m] * 0.3
    sub_NH = np.exp(-(LAT[:, None] - phi_sub_NH)**2 / (2*7**2))
    sub_SH = np.exp(-(LAT[:, None] - phi_sub_SH)**2 / (2*7**2))
    sub_mo[m] = (1.0 - 0.5 * (sub_NH + sub_SH)).astype(np.float32)
    sub_mo[m] = np.clip(sub_mo[m], 0.1, 1.0)

# 6. Lake radiator: additive
LAKE_RAD_STRENGTH = 0.30
d_lake = distance_transform_edt(~lake)
d_lake_km = d_lake * (R_M * cosp.mean() * DLON / 1000)
lake_boost = LAKE_RAD_STRENGTH * np.exp(-d_lake_km / 300.0)   # 300 km decay per canon
lake_boost = np.where(land, lake_boost, 0)

# ==== Combine ====
log("assembling monthly precip with ITCZ-migrating baseline")
Pmon = np.zeros((12, N_ROWS, N_COLS), dtype=np.float32)
for m in range(12):
    # Shift p_zonal_baseline peak to migrate with ITCZ position
    # ITCZ_month is defined earlier as ±17° annual cycle
    itcz_shift = ITCZ_month[m]
    # Baseline computed with lat-itcz_shift so peak moves to itcz_shift
    p_base_m = p_zonal_baseline((LAT - itcz_shift).astype(np.float64))
    P = p_base_m[:, None] * oceanicity_mo[m] * oro_mo[m] * itcz_mo[m] * sub_mo[m]
    P = P * (1.0 + lake_boost * 2.0)
    Pmon[m] = (P / 12).astype(np.float32)

Pann = Pmon.sum(axis=0)

# ==== Calibrate to canon ====
cosphi_2d = np.broadcast_to(cosp[:, None], Pann.shape)
raw_mean = float((Pann[land] * cosphi_2d[land]).sum() / cosphi_2d[land].sum())
log(f"raw Pann land-mean: {raw_mean:.1f} mm/yr")

if abs(raw_mean - CANON_PANN)/CANON_PANN > 0.05:
    scale = CANON_PANN / raw_mean
    Pann = Pann * scale; Pmon = Pmon * scale
    log(f"scaled by {scale:.3f} to hit canon")

# Re-check
final_mean = float((Pann[land] * cosphi_2d[land]).sum() / cosphi_2d[land].sum())
log(f"final Pann land-mean: {final_mean:.1f} mm/yr")

# Distribution
land_vals = Pann[land]
log(f"Pann distribution (land): p10={np.percentile(land_vals,10):.0f}, p25={np.percentile(land_vals,25):.0f}, p50={np.percentile(land_vals,50):.0f}, p75={np.percentile(land_vals,75):.0f}, p90={np.percentile(land_vals,90):.0f}, max={land_vals.max():.0f}")

# Habitability-slant check
frac_arid = float((land_vals < 250).sum() / len(land_vals))
frac_wet = float((land_vals > 2000).sum() / len(land_vals))
log(f"land under 250 mm/yr (arid): {100*frac_arid:.1f}%; land over 2000 (wet): {100*frac_wet:.1f}%")

# ==== Upsample and save ====
log("saving")
Pann_f = upsample(Pann)
np.savez_compressed(f"{DATA}/l6_precip_v12.npz",
    Pann=Pann_f, Pmon=Pmon,   # Pmon at coarse resolution
    lat=LAT_F, lon=LON_F, lat_mo=LAT.astype(np.float32), lon_mo=LON.astype(np.float32),
    _meta=np.array([f"L6 v13 parametric: P_base × oceanicity × oro × ITCZ × subsidence × lake; Pann {final_mean:.1f} (canon 980.6)"]))
log(f"saved ({os.path.getsize(f'{DATA}/l6_precip_v12.npz')/1e6:.1f} MB)")

# Audit
fig, ax = plt.subplots(figsize=(20, 10), dpi=100)
disp = np.where(land_f, Pann_f, np.nan)
im = ax.imshow(disp, aspect='auto', cmap='viridis', vmin=0, vmax=3000, extent=[0,360,-90,90])
plt.colorbar(im, ax=ax, shrink=0.7, label="Pann (mm/yr)")
ax.imshow(np.where(land_f==0, 1.0, np.nan), aspect='auto', cmap='Blues_r', vmin=0, vmax=1, extent=[0,360,-90,90], alpha=0.3)
ax.set_title(f"L6 v13 Annual Precip — land mean {final_mean:.0f} mm/yr (canon 980.6)")
plt.tight_layout(); plt.savefig(f"{OUT}/audit_70_l6_precip_ann.png", dpi=100); plt.close()

log(f"TOTAL {time.time()-t0:.1f}s")
print(f"=== L6 v13 DONE — Pann {final_mean:.0f} mm/yr, {100*frac_arid:.0f}% arid, {100*frac_wet:.0f}% wet ===")
