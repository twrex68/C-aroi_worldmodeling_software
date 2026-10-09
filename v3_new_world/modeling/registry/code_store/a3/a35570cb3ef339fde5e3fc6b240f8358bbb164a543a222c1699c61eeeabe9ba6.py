"""L5 v2: Monthly wind fields from monthly EBM T + seasonal ITCZ.
Compute on coarse grid, save monthly at coarse, annual mean at full res.
"""
import numpy as np, os, time
from scipy.ndimage import gaussian_filter
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

t0 = time.time()
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"
OUT = f"{PIPE}/l4_intermediates"
def log(m): print(f"[{time.time()-t0:6.1f}s] {m}", flush=True)

# constants
R_M = 6530.0 * 1.60934 * 1000
OMEGA = 2*np.pi/(28*3600)
G_CE = 1.215 * 9.81
RHO_A = 1.42
R_D = 287.0
H_ATM = 8000.0
R_ATM = 1.0 / (3.0 * 86400.0)
CD = 1.3e-3
CURL_CAP = 5e-7

# Full-res grid for outputs
N_ROWS_F, N_COLS_F = 2625, 5250
LAT_F = np.linspace(90 - 90/N_ROWS_F, -90 + 90/N_ROWS_F, N_ROWS_F)
LON_F = np.linspace(360/N_COLS_F/2, 360 - 360/N_COLS_F/2, N_COLS_F)

# Coarse grid for computation
N_ROWS, N_COLS = 656, 1312
LAT = np.linspace(90 - 90/N_ROWS, -90 + 90/N_ROWS, N_ROWS)
phi = np.deg2rad(LAT); cosp = np.cos(phi); sinp = np.sin(phi)
f_cor = 2*OMEGA*sinp
DLAT = np.deg2rad(180.0/N_ROWS); DLON = np.deg2rad(360.0/N_COLS)
sigma_lat = 400e3 / (R_M * DLAT)
sigma_lon = 400e3 / (R_M * cosp.max() * DLON)
pole_mask = np.abs(cosp[:, None]) < 0.05

def coarsen(a):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((N_COLS, N_ROWS), Image.BOX), dtype=np.float64)
def upsample(a):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((N_COLS_F, N_ROWS_F), Image.BILINEAR), dtype=np.float32)

log("loading Tmon + feedback delta")
ebm = np.load(f"{PIPE}/step1_ebm_v0.npz")
if "Tmon_ocean_advected" in ebm.files:
    Tmon_fb_f = ebm["Tmon_ocean_advected"].astype(np.float64)
    print("Using Tmon_ocean_advected")
else:
    Tmon_f = ebm["Tmon"].astype(np.float64)
    delta = (ebm["Tann_feedback_iter1"] - ebm["Tann"]).astype(np.float64)
    Tmon_fb_f = Tmon_f + delta[None, :, :]
# coarsen
Tmon = np.stack([coarsen(Tmon_fb_f[m]) for m in range(12)])
log(f"Tmon coarsened: {Tmon.shape}")

ITCZ_month = 17.0 * np.sin(2*np.pi * (np.arange(12) - 3) / 12)

def p_zonal(lat_deg, itcz_shift):
    la = np.abs(lat_deg)
    p = np.zeros_like(lat_deg, dtype=np.float64)
    bp = [(0, -1.0), (10, 2.0), (25, 12.0), (40, 12.0), (55, -18.0), (70, -18.0), (90, -2.0)]
    for i in range(len(bp)-1):
        lo_l, lo_p = bp[i]; hi_l, hi_p = bp[i+1]
        mask = (la >= lo_l) & (la <= hi_l)
        p[mask] = lo_p + (hi_p - lo_p) * (la[mask] - lo_l)/(hi_l - lo_l)
    shift = -3.0 * np.exp(-((lat_deg - itcz_shift)/8.0)**2)
    return p + shift

# Monthly at COARSE grid (only what we save)
tau_u_mo = np.zeros((12, N_ROWS, N_COLS), dtype=np.float32)
tau_v_mo = np.zeros((12, N_ROWS, N_COLS), dtype=np.float32)
curl_mo = np.zeros((12, N_ROWS, N_COLS), dtype=np.float32)

scale_thermal = 0.3
CAP = 30.0

log("solving each month")
for mo in range(12):
    itcz = ITCZ_month[mo]
    T = Tmon[mo]
    p_z = p_zonal(LAT.astype(np.float64), itcz)
    T_zonal = np.nanmean(T, axis=1)
    T_dev = np.clip(T - T_zonal[:, None], -20, 20)
    p_thermal = -RHO_A * H_ATM * G_CE / R_D * scale_thermal * T_dev
    p_Pa = p_z[:, None] * 100 + p_thermal
    p_Pa = gaussian_filter(p_Pa, sigma=(sigma_lat, sigma_lon), mode=("nearest", "wrap"))
    dp_dlam = (np.roll(p_Pa, -1, axis=1) - np.roll(p_Pa, 1, axis=1)) / (2*DLON)
    dp_dx = dp_dlam / (R_M * cosp[:, None])
    dp_dphi = np.zeros_like(p_Pa)
    dp_dphi[1:-1] = -(p_Pa[2:] - p_Pa[:-2]) / (2*DLAT)
    dp_dy = dp_dphi / R_M
    f2d = np.broadcast_to(f_cor[:, None], p_Pa.shape)
    denom = RHO_A * (R_ATM**2 + f2d**2)
    u = -(R_ATM*dp_dx + f2d*dp_dy) / denom
    v = (f2d*dp_dx - R_ATM*dp_dy) / denom
    u = np.where(pole_mask, 0, u); v = np.where(pole_mask, 0, v)
    umag = np.sqrt(u**2 + v**2)
    scale = np.where(umag > CAP, CAP/(umag+1e-30), 1.0)
    u *= scale; v *= scale
    umag = np.sqrt(u**2 + v**2)
    tau_u = RHO_A * CD * umag * u
    tau_v = RHO_A * CD * umag * v
    tau_u_mo[mo] = tau_u.astype(np.float32)
    tau_v_mo[mo] = tau_v.astype(np.float32)
    # Curl
    d_tauV_dx = (np.roll(tau_v, -1, axis=1) - np.roll(tau_v, 1, axis=1)) / (2*DLON)
    tuc = tau_u * cosp[:, None]
    d_tucdφ = np.zeros_like(tuc)
    d_tucdφ[1:-1] = (tuc[2:] - tuc[:-2]) / (2*DLAT)
    curl = (1.0/(R_M*cosp[:,None])) * (d_tauV_dx/DLON - d_tucdφ)
    curl_mo[mo] = np.clip(curl, -CURL_CAP, CURL_CAP).astype(np.float32)
    if mo in (0, 3, 6, 9):
        log(f"  month {mo+1:2d}: itcz={itcz:5.1f}°, τu peak [{tau_u.min()*1000:.0f}, {tau_u.max()*1000:.0f}] mPa")

# Annual means at coarse then upsample to full
tau_u_ann_c = tau_u_mo.mean(axis=0)
tau_v_ann_c = tau_v_mo.mean(axis=0)
curl_ann_c = curl_mo.mean(axis=0)
tau_u_ann = upsample(tau_u_ann_c)
tau_v_ann = upsample(tau_v_ann_c)
curl_ann = upsample(curl_ann_c)
u_zonal_ann_c = np.nanmean([tau_u_mo[m]/(RHO_A*CD*np.sqrt(tau_u_mo[m]**2+tau_v_mo[m]**2+1e-20)) * np.sqrt(np.sqrt(tau_u_mo[m]**2+tau_v_mo[m]**2)/(RHO_A*CD)) for m in range(12)], axis=0)
# actually just use annual-mean tau -> u
umag_ann = np.sqrt(tau_u_ann_c**2 + tau_v_ann_c**2)
U_ann = np.sqrt(umag_ann / (RHO_A * CD + 1e-30))
u_zonal_ann = np.nanmean(np.sign(tau_u_ann_c) * U_ann, axis=1)
# Upsample to full-res 1D
u_zonal_ann_f = np.interp(LAT_F, LAT[::-1], u_zonal_ann[::-1])[::-1] if False else np.interp(LAT_F, LAT, u_zonal_ann)
log(f"τ_u annual peaks (full-res): [{tau_u_ann.min()*1000:.0f}, {tau_u_ann.max()*1000:.0f}] mPa")

# Save
if not os.path.exists(f"{PIPE}/step2_l5_winds_v1_prev.npz"):
    import shutil; shutil.copy(f"{PIPE}/step2_l5_winds_v0.npz", f"{PIPE}/step2_l5_winds_v1_prev.npz")
    log("backed up v1 -> step2_l5_winds_v1_prev.npz")

np.savez_compressed(f"{PIPE}/step2_l5_winds_v0.npz",
    # Full-res annual (for L4 and immediate use)
    tau_u_ann=tau_u_ann.astype(np.float32), tau_v_ann=tau_v_ann.astype(np.float32),
    curl_tau_ann=curl_ann.astype(np.float32),
    u_zonal_ann=u_zonal_ann_f.astype(np.float32),
    # Coarse-res monthly (for L6 seasonal)
    tau_u_mo=tau_u_mo, tau_v_mo=tau_v_mo, curl_tau_mo=curl_mo,
    lat_mo=LAT.astype(np.float32), lon_mo=np.linspace(360/N_COLS/2, 360-360/N_COLS/2, N_COLS).astype(np.float32),
    lat=LAT_F, lon=LON_F,
    itcz_month=ITCZ_month.astype(np.float32),
    _meta=np.array([f"L5 v2 pressure-balance MONTHLY winds; monthly at {N_ROWS}x{N_COLS}, annual at {N_ROWS_F}x{N_COLS_F}; uses Tmon + iter1 feedback delta"]))
log(f"saved L5 v2 ({os.path.getsize(f'{PIPE}/step2_l5_winds_v0.npz')/1e6:.1f} MB)")

# audit: seasonal τ_u
fig, axes = plt.subplots(2, 2, figsize=(20, 12), dpi=90)
for i, mo in enumerate([0, 3, 6, 9]):
    ax = axes.flat[i]
    im = ax.imshow(tau_u_mo[mo]*1000, aspect='auto', cmap='RdBu_r', vmin=-200, vmax=200, extent=[0,360,-90,90])
    ax.set_title(f"Month {mo+1}: τ_u (mPa), ITCZ {ITCZ_month[mo]:.0f}°")
    plt.colorbar(im, ax=ax, shrink=0.7)
plt.suptitle("L5 v2 monthly zonal wind stress"); plt.tight_layout()
plt.savefig(f"{OUT}/audit_60_l5v2_monthly_tau.png", dpi=90); plt.close()
log(f"wrote audit_60")
log(f"TOTAL {time.time()-t0:.1f}s")
print("=== L5 v2 DONE ===")
