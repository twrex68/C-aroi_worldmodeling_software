"""L5 v1 — winds from pressure balance (option ii, per author instruction).

Physics:
  Linear damping momentum balance at each cell:
    r_a·u - f·v = -(1/ρ_a)·∂p/∂x
    r_a·v + f·u = -(1/ρ_a)·∂p/∂y
  Solving:
    u = -[r_a·∂p/∂x + f·∂p/∂y] / (ρ_a·(r_a²+f²))
    v =  [f·∂p/∂x - r_a·∂p/∂y] / (ρ_a·(r_a²+f²))
  → geostrophic in mid-latitudes (r_a << f), cross-isobar down-gradient near equator (r_a ~ f).

Surface pressure field:
  p(x,y) = p_zonal(φ) + p_thermal(x,y)
  - p_zonal(φ): prescribed Earth-analog latitudinal pattern
    (equatorial low, subtropical high, subpolar low, polar high) scaled for Cëaroi.
  - p_thermal(x,y) = -ρ_a·H_atm·g/R_d · (T_column - T_zonal_mean)
    Thermal lows over warm columns (land in summer, tropical ocean); highs over
    cold columns (land in winter, polar ice). Uses EBM annual-mean T.

This puts subtropical anticyclones OVER OCEAN BASINS (because oceans are cool
relative to land at those latitudes), which concentrates wind curl over the
gyre-driving regions rather than in symmetric zonal bands — the mechanism
the current L5 v0.1 lacks.
"""
import numpy as np, os, time
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

t0 = time.time()
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"
OUT = f"{PIPE}/l4_intermediates"
def log(m): print(f"[{time.time()-t0:6.1f}s] {m}", flush=True)

# ==== constants ====
N_ROWS, N_COLS = 2625, 5250
R_M = 6530.0 * 1.60934 * 1000
OMEGA = 2*np.pi/(28*3600)
G = 1.215 * 9.81                  # Cëaroi surface gravity
RHO_A = 1.42                      # Cëaroi surface air density
R_D = 287.0                       # dry-air gas constant J/(kg·K)
H_ATM = 8000.0                    # atmospheric column thickness scale, m
R_ATM = 1.0 / (3.0 * 86400.0)     # atmospheric Rayleigh drag ~3-day timescale, s⁻¹
CD_OCEAN = 1.3e-3                 # drag coefficient over ocean

LAT_V = np.linspace(90 - 90/N_ROWS, -90 + 90/N_ROWS, N_ROWS)
LON_V = np.linspace(360/N_COLS/2, 360 - 360/N_COLS/2, N_COLS)
phi = np.deg2rad(LAT_V)
DLAT_RAD = np.deg2rad(180.0/N_ROWS)
DLON_RAD = np.deg2rad(360.0/N_COLS)
cosp = np.cos(phi)
f_coriolis = 2 * OMEGA * np.sin(phi)   # Coriolis param, sign-carrying

# ==== load inputs ====
log("loading EBM + geometry")
ebm = np.load(f"{PIPE}/step1_ebm_v0.npz")
# Use latest feedback-updated T if available (SST-L5-L4 iteration)
feedback_iters = sorted([int(k.replace("Tann_feedback_iter", "")) for k in ebm.files if k.startswith("Tann_feedback_iter")])
if feedback_iters:
    latest = feedback_iters[-1]
    T_ann = ebm[f"Tann_feedback_iter{latest}"].astype(np.float64)
    print(f"USING Tann_feedback_iter{latest} for L5 v1")
else:
    T_ann = ebm["Tann"].astype(np.float64)   # annual-mean surface T (°C)
land = np.load(f"{DATA}/g9_land_v3fix9.npy")
elev = np.load(f"{DATA}/g9_elev_v3fix9.npy")
log(f"T_ann range: [{T_ann.min():.1f}, {T_ann.max():.1f}] °C")

# ==== construct surface pressure field ====
# 1. Zonal-mean pressure profile p_z(φ): Earth-analog, scaled for Cëaroi (28h day → slightly weaker mid-lat)
#    equatorial low ~-4 hPa, subtropical high ~+8 hPa at ~30°, subpolar low ~-4 hPa at ~65°, polar +2 hPa
log("building zonal-mean pressure profile")
def p_zonal(lat_deg):
    """Piecewise-linear zonal-mean surface pressure profile with realistic
    gradients in each belt (equatorial low, trade transition, subtropical high,
    westerly gradient zone, subpolar low, polar rise). Gradients tuned to give
    ~10 m/s westerlies in the 40-55° band via linear-drag balance.
    """
    la = np.abs(lat_deg)
    p = np.zeros_like(lat_deg, dtype=np.float64)
    # define breakpoints (deg latitude, pressure hPa)
    # equator ITCZ low → subtrop high → subpolar low → polar high
    bp = [(0, -1.0), (10, 2.0), (25, 12.0), (40, 12.0), (55, -18.0), (70, -18.0), (90, -2.0)]
    for i in range(len(bp)-1):
        lo_l, lo_p = bp[i]; hi_l, hi_p = bp[i+1]
        mask = (la >= lo_l) & (la <= hi_l)
        p[mask] = lo_p + (hi_p - lo_p) * (la[mask] - lo_l) / (hi_l - lo_l)
    return p  # in hPa
p_z_prof = p_zonal(LAT_V)
log(f"p_zonal peaks: eq {p_z_prof[N_ROWS//2]:.1f}, 30N {p_z_prof[np.argmin(np.abs(LAT_V-30))]:.1f}, 65N {p_z_prof[np.argmin(np.abs(LAT_V-65))]:.1f}, 85N {p_z_prof[np.argmin(np.abs(LAT_V-85))]:.1f} hPa")

# 2. Thermal pressure anomaly from column temperature deviation
#    p_thermal ≈ -ρ_a·H·g/R_d · ΔT_column, in Pa (ΔT in K)
#    Use surface T deviation from zonal mean as proxy for column T deviation (scale factor ~0.5 for damping at altitude)
log("computing thermal pressure anomaly from EBM T")
T_zonal = np.nanmean(T_ann, axis=1)   # zonal mean T at each latitude
T_dev = T_ann - T_zonal[:, None]      # surface T deviation from zonal mean
# thermal pressure signal scale-factor: at surface ΔT=10K → column-mean deviation ~5K → Δp ~ -12 hPa
# so per K: Δp ~ -1.2 hPa. Formula: Δp = -RHO_A * H_ATM * G / R_D * 0.5 * ΔT / 100 (Pa → hPa)
T_dev = np.clip(T_dev, -20, 20)  # clip extreme spots (ice caps etc)
scale_thermal = 0.3              # column-averaged deviation ~0.3x surface, tuned for realistic hPa signal
p_thermal_Pa = -RHO_A * H_ATM * G / R_D * scale_thermal * T_dev
p_thermal_hPa = p_thermal_Pa / 100.0
log(f"thermal p range: [{p_thermal_hPa.min():.1f}, {p_thermal_hPa.max():.1f}] hPa (dev-from-zonal-mean signal)")

# Total pressure field (hPa, converted to Pa for calculations)
p_hPa = p_z_prof[:, None] + p_thermal_hPa
p_Pa = p_hPa * 100.0

# Smooth mildly (500 km scale) to avoid noisy gradients on tiny features
from scipy.ndimage import gaussian_filter
sigma_lat = 400e3 / (R_M * DLAT_RAD)   # cells for 500 km meridional
sigma_lon_typical = 400e3 / (R_M * cosp.max() * DLON_RAD)
log(f"smoothing p with σ_lat≈{sigma_lat:.1f} cells, σ_lon≈{sigma_lon_typical:.1f} cells (400 km)")
# use anisotropic scaling — Gaussian filter takes tuple (sigma_y, sigma_x)
p_Pa = gaussian_filter(p_Pa, sigma=(sigma_lat, sigma_lon_typical), mode=("nearest", "wrap"))
log(f"smoothed p_Pa range: [{p_Pa.min()/100:.1f}, {p_Pa.max()/100:.1f}] hPa")

# ==== pressure gradient on sphere ====
log("pressure gradient")
# ∂p/∂x = 1/(a cosφ) · ∂p/∂λ (using centered differences with wrap)
dp_dlam = (np.roll(p_Pa, -1, axis=1) - np.roll(p_Pa, 1, axis=1)) / (2*DLON_RAD)
dp_dx = dp_dlam / (R_M * cosp[:, None])
# ∂p/∂y = 1/a · ∂p/∂φ (no wrap in latitude)
dp_dphi = np.zeros_like(p_Pa)
dp_dphi[1:-1] = -(p_Pa[2:] - p_Pa[:-2]) / (2*DLAT_RAD)  # sign fix: LAT decreases with row
dp_dy = dp_dphi / R_M

# ==== solve linear-friction balance for u, v ====
log("solving momentum balance")
f2d = np.broadcast_to(f_coriolis[:, None], p_Pa.shape)
denom = RHO_A * (R_ATM**2 + f2d**2)
u = -(R_ATM * dp_dx + f2d * dp_dy) / denom
v =  (f2d * dp_dx - R_ATM * dp_dy) / denom
u = u.astype(np.float64); v = v.astype(np.float64)
# Exclude poles (numerically pathological, unresolved features) and cap winds
pole_mask = np.abs(cosp[:, None]) < 0.05
u = np.where(pole_mask, 0, u); v = np.where(pole_mask, 0, v)
umag_pre = np.sqrt(u**2 + v**2)
CAP = 30.0
scale_cap = np.where(umag_pre > CAP, CAP / (umag_pre + 1e-30), 1.0)
u = u * scale_cap; v = v * scale_cap
umag = np.sqrt(u**2 + v**2)
log(f"wind |U| stats: min {umag.min():.2f}, mean {umag.mean():.2f}, max {umag.max():.2f} m/s (canon trade ~8-12, westerly ~12)")
log(f"u zonal-mean at 45°N: {np.nanmean(u[np.argmin(np.abs(LAT_V-45))]):.2f} m/s")
log(f"u zonal-mean at 15°N: {np.nanmean(u[np.argmin(np.abs(LAT_V-15))]):.2f} m/s")
log(f"u zonal-mean at -45°S: {np.nanmean(u[np.argmin(np.abs(LAT_V+45))]):.2f} m/s")

# ==== wind stress τ ====
tau_u = (RHO_A * CD_OCEAN * umag * u).astype(np.float32)
tau_v = (RHO_A * CD_OCEAN * umag * v).astype(np.float32)
log(f"τ_u range: [{tau_u.min()*1000:.1f}, {tau_u.max()*1000:.1f}] mPa")
log(f"τ_u zonal-mean at 45°N: {np.nanmean(tau_u[np.argmin(np.abs(LAT_V-45))])*1000:.1f} mPa (canon +100..+200)")
log(f"τ_u zonal-mean at 15°N: {np.nanmean(tau_u[np.argmin(np.abs(LAT_V-15))])*1000:.1f} mPa (canon -60..-110)")

# ==== curl(τ) on sphere ====
log("curl(τ)")
d_tauV_dx = (np.roll(tau_v, -1, axis=1) - np.roll(tau_v, 1, axis=1)) / (2*DLON_RAD)
tuc = tau_u * np.broadcast_to(cosp[:, None], tau_u.shape)
d_tucdφ = np.zeros_like(tuc)
d_tucdφ[1:-1] = (tuc[2:] - tuc[:-2]) / (2*DLAT_RAD)
curl_tau_ann = (1.0/(R_M * np.broadcast_to(cosp[:, None], tuc.shape))) * (d_tauV_dx/DLON_RAD - d_tucdφ)
curl_tau_ann = curl_tau_ann.astype(np.float32)
# Clip pathological cells (from smoothed piecewise-linear discontinuities); real curl ~1e-7 N/m³
CURL_CAP = 5e-7
curl_tau_ann = np.clip(curl_tau_ann, -CURL_CAP, CURL_CAP)
log(f"curl(τ) range: [{np.nanmin(curl_tau_ann):.2e}, {np.nanmax(curl_tau_ann):.2e}] N/m³")
log(f"  at 30°N: {np.nanmean(curl_tau_ann[np.argmin(np.abs(LAT_V-30))]):.2e}")
log(f"  at 30°S: {np.nanmean(curl_tau_ann[np.argmin(np.abs(LAT_V+30))]):.2e}")

# hemispheric asymmetry check
def integrated_curl_in_band(lat_lo, lat_hi):
    rows = np.where((LAT_V > lat_lo) & (LAT_V < lat_hi))[0]
    return float(np.abs(curl_tau_ann[rows]).mean())

nh_curl_ampl = integrated_curl_in_band(20, 45)
sh_curl_ampl = integrated_curl_in_band(-45, -20)
log(f"NH/SH curl amplitude ratio (subtropical): {nh_curl_ampl/sh_curl_ampl:.2f} (v0.1 was ~1.0; canon target NH>SH by ~1.5-1.6)")

# ==== save v1 (backup v0.1 first) ====
import shutil
if not os.path.exists(f"{PIPE}/step2_l5_winds_v0_1_prev.npz"):
    shutil.copy(f"{PIPE}/step2_l5_winds_v0.npz", f"{PIPE}/step2_l5_winds_v0_1_prev.npz")
    log("backed up v0.1 → step2_l5_winds_v0_1_prev.npz")

# monthly stubs (annual repeated) — proper seasonal to be added if needed
u_ann_1d = np.nanmean(u, axis=1).astype(np.float32)
v_ann_1d = np.nanmean(v, axis=1).astype(np.float32)
np.savez_compressed(f"{PIPE}/step2_l5_winds_v0.npz",
    u_ann=u.astype(np.float32), v_ann=v.astype(np.float32),
    u_zonal_ann=u_ann_1d, v_zonal_ann=v_ann_1d,
    tau_u_ann=tau_u, tau_v_ann=tau_v,
    curl_tau_ann=curl_tau_ann,
    p_surface_hPa=(p_Pa/100).astype(np.float32),
    p_thermal_hPa=p_thermal_hPa.astype(np.float32),
    p_zonal_hPa=p_z_prof.astype(np.float32),
    lat=LAT_V, lon=LON_V,
    _meta=np.array([f"L5 v1 pressure-balance winds; r_atm={R_ATM:.3e}, H_atm={H_ATM}, ρ_a={RHO_A}, scale_thermal={scale_thermal}; NH/SH subtropical curl ratio {nh_curl_ampl/sh_curl_ampl:.2f}"]))
log(f"saved L5 v1 to step2_l5_winds_v0.npz ({os.path.getsize(f'{PIPE}/step2_l5_winds_v0.npz')/1e6:.1f} MB)")

# ==== audit maps ====
log("audit maps")
fig, ax = plt.subplots(figsize=(20, 10), dpi=100)
im = ax.imshow(p_Pa/100, aspect='auto', cmap='RdBu_r', vmin=-15, vmax=15, extent=[0, 360, -90, 90])
plt.colorbar(im, ax=ax, shrink=0.7, label="surface pressure anomaly (hPa)")
ax.imshow(np.where(land == 1, 1.0, np.nan), aspect='auto', cmap='gray_r', vmin=0, vmax=1, extent=[0, 360, -90, 90], alpha=0.35)
ax.set_title("L5 v1: surface pressure — zonal-mean + thermal continental anomaly")
ax.set_xlabel("lon"); ax.set_ylabel("lat")
plt.tight_layout(); plt.savefig(f"{OUT}/audit_20_l5_pressure.png", dpi=100); plt.close()

fig, ax = plt.subplots(figsize=(20, 10), dpi=100)
im = ax.imshow(curl_tau_ann, aspect='auto', cmap='RdBu_r',
                vmin=-np.nanpercentile(np.abs(curl_tau_ann), 99),
                vmax=np.nanpercentile(np.abs(curl_tau_ann), 99), extent=[0, 360, -90, 90])
plt.colorbar(im, ax=ax, shrink=0.7, label="curl(τ) N/m³")
ax.imshow(np.where(land == 1, 1.0, np.nan), aspect='auto', cmap='gray_r', vmin=0, vmax=1, extent=[0, 360, -90, 90], alpha=0.4)
ax.set_title("L5 v1: wind stress curl — asymmetric, concentrated over ocean basins")
ax.set_xlabel("lon"); ax.set_ylabel("lat")
plt.tight_layout(); plt.savefig(f"{OUT}/audit_21_l5_curl.png", dpi=100); plt.close()

log(f"TOTAL L5 v1: {time.time()-t0:.1f}s")
print("=== DONE ===")
