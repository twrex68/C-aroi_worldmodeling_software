"""L7 v13: Köppen-Geiger classification from Tmon + Pmon.

Standard Köppen algorithm on the monthly climatology, then upsampled to full res.
Canon target: A24.4/B41.8/C17.4/D5.6/E10.8 land split.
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

# Load L6 + T
log("loading Tmon + Pmon")
ebm = np.load(f"{PIPE}/step1_ebm_v0.npz")
l6 = np.load(f"{DATA}/l6_precip_v12.npz")
Tmon_full = ebm["Tmon_ocean_advected"] if "Tmon_ocean_advected" in ebm.files else (ebm["Tmon"] + (ebm["Tann_feedback_iter1"] - ebm["Tann"])[None,:,:])
Pmon = l6["Pmon"]   # (12, 656, 1312)
land_f = np.load(f"{DATA}/g9_land_v3fix9.npy")
N_ROWS, N_COLS = Pmon.shape[1], Pmon.shape[2]
N_ROWS_F, N_COLS_F = land_f.shape
LAT = np.linspace(90 - 90/N_ROWS, -90 + 90/N_ROWS, N_ROWS)
LAT_F = np.linspace(90 - 90/N_ROWS_F, -90 + 90/N_ROWS_F, N_ROWS_F)

def coarsen(a):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((N_COLS, N_ROWS), Image.BOX), dtype=np.float32)

# Coarsen T and land to Pmon resolution
Tmon = np.stack([coarsen(Tmon_full[m]) for m in range(12)]).astype(np.float32)
land = coarsen(land_f.astype(np.float32)) > 0.5

# ==== Köppen classification ====
log("computing Köppen classes")
T_ann = Tmon.mean(axis=0)
T_cold = Tmon.min(axis=0)
T_warm = Tmon.max(axis=0)
n_warm_months = (Tmon >= 10).sum(axis=0)   # count of months ≥10°C
P_ann = Pmon.sum(axis=0)   # mm/yr
P_min = Pmon.min(axis=0)
P_max = Pmon.max(axis=0)

# Wet/dry seasons for arid threshold
# NH summer = MJJAS (indices 4-8); SH summer = ONDJFM
# Simpler: use half-year sums
p_hi = np.stack([Pmon[[m for m in [3,4,5,6,7,8]]].sum(axis=0), Pmon[[m for m in [9,10,11,0,1,2]]].sum(axis=0)])
# NH gets summer=MJJAS (index 3-8), SH gets ONDJFM (9-2)
# Determine which half-year is warm for each latitude
Tmon_JJA = Tmon[[5,6,7]].mean(axis=0)  # NH summer
Tmon_DJF = Tmon[[11,0,1]].mean(axis=0)  # SH summer / NH winter
is_NH_warm = Tmon_JJA > Tmon_DJF
# For NH: summer half is MJJAS (indices 3-8), for SH: ONDJFM (9-2)
warm_half_P = np.where(is_NH_warm[None,:,:], p_hi[0:1], p_hi[1:2]).squeeze(0)
cold_half_P = np.where(is_NH_warm[None,:,:], p_hi[1:2], p_hi[0:1]).squeeze(0)

# Aridity threshold (Köppen B): 
# T_thresh = 10 * (T_ann - 10) + 300*f_summer_precip
frac_summer = warm_half_P / (P_ann + 1e-6)
P_thresh = 20 * T_ann + (280 * np.clip(frac_summer, 0, 1))   # simplified aridity threshold
is_arid = P_ann < P_thresh
is_semi_arid = (P_ann >= P_thresh/2) & (P_ann < P_thresh)
is_true_desert = P_ann < P_thresh/2

# E: polar (no month >10°C or T_warm < 10)
is_E = T_warm < 10
# Within E: EF (tundra vs perpetual frost)  
is_EF = T_warm < 0
is_ET = is_E & ~is_EF

# A: tropical (T_cold >= 18°C, not arid)
is_A = (T_cold >= 18) & ~is_arid & ~is_E
# Subdivide A: Af (wet all year, P_min >= 60), Am (monsoon), Aw (dry winter)
is_Af = is_A & (P_min >= 60)
is_Aw = is_A & ~is_Af & (P_ann >= 25 * (100 - P_min))
is_Am = is_A & ~is_Af & ~is_Aw

# B: arid (already computed)
is_B = is_arid & ~is_E
is_BW = is_true_desert & ~is_E   # desert
is_BS = is_semi_arid & ~is_E     # steppe

# C: temperate (T_cold >= -3 and < 18, T_warm >= 10, not arid, not E)
is_C = (T_cold >= -3) & (T_cold < 18) & (T_warm >= 10) & ~is_arid & ~is_E
# Cf, Cs, Cw
Pw_min = np.minimum(warm_half_P/6, cold_half_P/6)   # driest month of warm half
Pc_min = cold_half_P.min() if False else np.minimum(warm_half_P/6, cold_half_P/6)
is_Cs = is_C & (warm_half_P/6 < 40) & (cold_half_P > 3 * warm_half_P)   # dry summer
is_Cw = is_C & (cold_half_P/6 < warm_half_P/60) & (warm_half_P > 10 * cold_half_P/6)   # dry winter
is_Cf = is_C & ~is_Cs & ~is_Cw   # no dry season

# D: continental (T_cold < -3, T_warm >= 10)
is_D = (T_cold < -3) & (T_warm >= 10) & ~is_arid & ~is_E
is_Ds = is_D & (warm_half_P/6 < 40) & (cold_half_P > 3 * warm_half_P)
is_Dw = is_D & (cold_half_P/6 < warm_half_P/60) & (warm_half_P > 10 * cold_half_P/6)
is_Df = is_D & ~is_Ds & ~is_Dw

# Assemble KZONE array
codes = {
    "Af": 1, "Am": 2, "Aw": 3,
    "BWh": 4, "BWk": 5, "BSh": 6, "BSk": 7,
    "Csa": 8, "Csb": 9, "Cwa": 10, "Cwb": 11, "Cfa": 12, "Cfb": 13, "Cfc": 14,
    "Dsa": 15, "Dsb": 16, "Dsc": 17, "Dwa": 18, "Dwb": 19, "Dwc": 20,
    "Dfa": 21, "Dfb": 22, "Dfc": 23, "Dfd": 24,
    "ET": 25, "EF": 26,
    "Ocean": 0
}
KZONE = np.zeros_like(T_ann, dtype=np.int32)
# A
KZONE = np.where(is_Af, codes["Af"], KZONE)
KZONE = np.where(is_Am, codes["Am"], KZONE)
KZONE = np.where(is_Aw, codes["Aw"], KZONE)
# B — sub-divide hot/cold by T_ann>=18
KZONE = np.where(is_BW & (T_ann >= 18), codes["BWh"], KZONE)
KZONE = np.where(is_BW & (T_ann < 18), codes["BWk"], KZONE)
KZONE = np.where(is_BS & (T_ann >= 18), codes["BSh"], KZONE)
KZONE = np.where(is_BS & (T_ann < 18), codes["BSk"], KZONE)
# C — simplified subdivision by T_warm
KZONE = np.where(is_Cs & (T_warm >= 22), codes["Csa"], KZONE)
KZONE = np.where(is_Cs & (T_warm < 22), codes["Csb"], KZONE)
KZONE = np.where(is_Cw & (T_warm >= 22), codes["Cwa"], KZONE)
KZONE = np.where(is_Cw & (T_warm < 22), codes["Cwb"], KZONE)
KZONE = np.where(is_Cf & (T_warm >= 22), codes["Cfa"], KZONE)
KZONE = np.where(is_Cf & (T_warm < 22) & (n_warm_months >= 4), codes["Cfb"], KZONE)
KZONE = np.where(is_Cf & (n_warm_months < 4), codes["Cfc"], KZONE)
# D
KZONE = np.where(is_Ds & (T_warm >= 22), codes["Dsa"], KZONE)
KZONE = np.where(is_Ds & (T_warm < 22), codes["Dsb"], KZONE)
KZONE = np.where(is_Dw & (T_warm >= 22), codes["Dwa"], KZONE)
KZONE = np.where(is_Dw & (T_warm < 22), codes["Dwb"], KZONE)
KZONE = np.where(is_Df & (T_warm >= 22), codes["Dfa"], KZONE)
KZONE = np.where(is_Df & (T_warm < 22) & (n_warm_months >= 4), codes["Dfb"], KZONE)
KZONE = np.where(is_Df & (n_warm_months < 4) & (T_cold >= -38), codes["Dfc"], KZONE)
KZONE = np.where(is_Df & (T_cold < -38), codes["Dfd"], KZONE)
# E
KZONE = np.where(is_ET, codes["ET"], KZONE)
KZONE = np.where(is_EF, codes["EF"], KZONE)
# Mask ocean
KZONE = np.where(land, KZONE, 0)

# Statistics
import numpy as np
phi_c = np.deg2rad(LAT); cosp = np.cos(phi_c)
w = np.broadcast_to(cosp[:, None], KZONE.shape)
land_w = float((w * land).sum())

def group_frac(codes_list):
    m = np.isin(KZONE, codes_list) & land
    return 100 * float((w[m]).sum() / land_w)

frac_A = group_frac([1,2,3])
frac_B = group_frac([4,5,6,7])
frac_BW = group_frac([4,5])
frac_BS = group_frac([6,7])
frac_C = group_frac([8,9,10,11,12,13,14])
frac_D = group_frac([15,16,17,18,19,20,21,22,23,24])
frac_E = group_frac([25,26])
total = frac_A + frac_B + frac_C + frac_D + frac_E
log(f"Köppen land split (v13): A={frac_A:.1f} / B={frac_B:.1f} (BW={frac_BW:.1f} + BS={frac_BS:.1f}) / C={frac_C:.1f} / D={frac_D:.1f} / E={frac_E:.1f}, sum={total:.1f}")
log(f"canon target:            A=24.4 / B=41.8 (BW=20.5 + BS=21.3) / C=17.4 / D=5.6 / E=10.8")

# Habitable land estimate (exclude BW, EF, EF-tundra hard)
inhab = np.isin(KZONE, [4, 5, 26]) & land  # BW deserts and EF frost
habitable = 100 - group_frac([4, 5, 26])
log(f"habitable (excl. true desert + perpetual frost): {habitable:.1f}% (canon ~68.7%)")

# Drift flags
if frac_B > 45 or frac_BW > 24:
    log(f"DRIFT-ALERT: arid B exceeds canon → more inhospitable. Consider reducing subsidence or increasing oceanicity.")
if frac_A < 20:
    log(f"DRIFT-ALERT: tropical A below canon → less wet tropics. Consider ITCZ enhancement +25%.")
if habitable < 65:
    log(f"DRIFT-ALERT: habitable fraction {habitable:.1f}% below canon 68.7%. Diagnosis needed.")

# Upsample and save
def upsample(a):
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((N_COLS_F, N_ROWS_F), Image.NEAREST), dtype=np.int32)
KZONE_f = upsample(KZONE.astype(np.float32))

legend_codes = np.array(sorted(codes.values()))
legend_names = np.array([k for k,v in sorted(codes.items(), key=lambda x: x[1])])

# Backup old file
if not os.path.exists(f"{DATA}/_pre-rerun/l7_koppen_v12_this-session-prev.npz"):
    import shutil; shutil.copy(f"{DATA}/l7_koppen_v12.npz", f"{DATA}/_pre-rerun/l7_koppen_v12_this-session-prev.npz")

np.savez_compressed(f"{DATA}/l7_koppen_v12.npz",
    KZONE=KZONE_f.astype(np.int32),
    legend_codes=legend_codes, legend_names=legend_names,
    lat=LAT_F, lon=np.linspace(360/N_COLS_F/2, 360-360/N_COLS_F/2, N_COLS_F),
    _meta=np.array([f"L7 v13: A={frac_A:.1f}/B={frac_B:.1f}/C={frac_C:.1f}/D={frac_D:.1f}/E={frac_E:.1f}, habitable {habitable:.1f}%"]))
log(f"saved ({os.path.getsize(f'{DATA}/l7_koppen_v12.npz')/1e6:.1f} MB)")

# Audit map
fig, ax = plt.subplots(figsize=(20, 10), dpi=100)
disp = np.where(land_f, KZONE_f, np.nan)
im = ax.imshow(disp, aspect='auto', cmap='tab20', vmin=1, vmax=26, extent=[0,360,-90,90])
plt.colorbar(im, ax=ax, shrink=0.7, label="Köppen zone code")
ax.set_title(f"L7 v13 Köppen — A{frac_A:.0f}/B{frac_B:.0f}/C{frac_C:.0f}/D{frac_D:.0f}/E{frac_E:.0f}, habitable {habitable:.0f}% (canon A24/B42/C17/D6/E11)")
plt.tight_layout(); plt.savefig(f"{OUT}/audit_80_l7_koppen.png", dpi=100); plt.close()

log(f"TOTAL {time.time()-t0:.1f}s")
print(f"=== L7 v13 DONE ===")
