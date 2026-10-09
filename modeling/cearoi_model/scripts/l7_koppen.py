"""
l7_koppen_v23.py -- Koppen classification on the v23 chain and the L6 v23 precipitation.

THRESHOLDS ARE EARTH-STANDARD AND UNCHANGED, for the reason v12 gave and which still holds:
Koppen's numbers are calibrated against VEGETATION, not against a planet. Cearoi's biosphere is
a canon Earth-analog, so the temperature at which tropical forest gives way to temperate forest
is a fact about the plants. The candidate Cearoi corrections (longer day, denser air, higher
gravity) are all second-order and less certain than the thresholds themselves.

TWO THINGS ARE CORRECTED, and both are basis errors rather than choices. They move the answer,
and neither was available to argue with in v12.

1. THE ARIDITY THRESHOLD IS A RATE, SO BOTH SIDES MUST BE PER UNIT TIME. Koppen's
   P_ann < 20*T + 280 is an empirical potential-evapotranspiration proxy calibrated on Earth's
   365-day year. Cearoi's year is 620 Earth days, so a Cearoi-year precipitation total compared
   against an Earth-year PET threshold makes the planet look 1.72x wetter than it is. v12 did
   exactly that. The comparison here uses P_earth_year (mm per 360 Earth days, from L6) against
   the unmodified Earth threshold, which is the same as scaling the threshold by 1.72 and using
   the Cearoi-year total. EXPECT MORE ARID LAND THAN v12 REPORTED. That is a correction, not a
   preference: the old figure was wrong in the direction of a friendlier world.

2. A MONTH IS 30 EARTH DAYS, per the author ruling, so the year has 20.67 of them, not 12.
   Every count-of-months criterion is really a DURATION -- "at least four months above 10 C" is
   a growing season of 120 days, and that is what a plant experiences. v12 counted twelfths of
   a Cearoi year, so its "four months" was 207 days, nearly twice the growing season Koppen
   meant. Counts here are in absolute 30-day months.

   Monthly values (the 40 mm dry-month test, the 3x and 10x seasonal ratios) are per 30 days and
   compare directly with Earth's. The annual value is the Earth-equivalent, because the annual
   tests are PET tests. Annual is therefore NOT the sum of the 20.67 monthly values; that is
   deliberate, and the two bases are named in every output.

SUMMER HALF is the contiguous half-year with the higher mean temperature, found per cell over a
cyclic window, so the hemispheres take care of themselves and no calendar months are assumed.

The strict piecewise Koppen summer-fraction rule (+280 / +140 / +0 at the 70% and 30% marks) is
used rather than v12's continuous blend, because it is the standard and easier to defend.
"""
import json, os, time
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu

t0 = time.time()
TAG = os.environ.get("TAG", "v23")
CH = os.environ.get("CHAIN", "chain_%s" % TAG)
# the chain's own tag can differ from this layer's output tag: L6/L7 are re-run on a frozen
# chain when only the L6/L7 physics changes, and re-tagging the chain for that would be a lie
CTAG = os.environ.get("CHAIN_TAG", os.path.basename(CH.rstrip("/")).replace("chain_", "") or TAG)
R_M = 6530.0 * 1.60934 * 1000.0
NROW, NCOL = 2625, 5250
SROW, SCOL = 656, 1312
N_PHASE = 12
YEAR_DAYS, MONTH_DAYS = 620.0, 30.0
N_MON = int(round(YEAR_DAYS / MONTH_DAYS))
LAM_AIR = 10.0 / (900.0 * 1000.0)
T_TROP, T_CD, T_GROW, T_HOT, T_SEV = 18.0, -3.0, 10.0, 22.0, -38.0
N_WARM_B = 4                      # months >= 10 C separating 'b' from 'c' -- 4 x 30 = 120 days
CANON = {"A": 24.4, "B": 41.8, "C": 17.4, "D": 5.6, "E": 10.8}

print("=" * 78)
print("L7 KOPPEN v23   (chain %s, %d months of %.0f Earth days)" % (CH, N_MON, MONTH_DAYS))
print("=" * 78)

land = np.load("g9_land_v11b.npy"); ocean = ~land
LAPSE_C_PER_KM = 6.5                 # environmental lapse rate, applied to the land side of
_elev_l = np.load("g9_elev_v13.npz")["elev"].astype(np.float64)   # the local equilibrium, as
ELEV_KM = np.where(land, np.maximum(_elev_l, 0.0) / 1000.0, 0.0)  # ebm_2d now does
E0 = np.load(os.path.join(CH, "ebm_zonal_%s.npz" % CTAG))
lat_z = E0["lat_zonal"].astype(np.float64)
rec_oc = E0["T_ocean_seasonal"].astype(np.float64)
rec_ld = E0["T_land_seasonal"].astype(np.float64)
W = np.load(os.path.join(CH, "l5_winds_%s.npz" % CTAG))
SSTf = np.load(os.path.join(CH, "sst_overturning_%s.npz" % CTAG))["sst"].astype(np.float64)
L6 = np.load("l6_precip_%s.npz" % TAG)
P_mon = L6["P_month"].astype(np.float64)              # mm in each 30-day month
P_earth = L6["P_earth_year"].astype(np.float64)       # mm per 360 Earth days (full res)
LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)

def coarsen(a):
    b = a[: (NROW // SROW) * SROW, : (NCOL // SCOL) * SCOL]
    return b.reshape(SROW, NROW // SROW, SCOL, NCOL // SCOL).mean((1, 3))

lat_s = coarsen(np.repeat(LAT[:, None], NCOL, 1))[:, 0]
ELEV_S = coarsen(ELEV_KM)
oc_s = coarsen(ocean.astype(float)) > 0.5
land_s = ~oc_s
u_s, v_s = coarsen(W["u"].astype(np.float64)), coarsen(W["v"].astype(np.float64))
sst_s = coarsen(np.where(ocean, np.nan_to_num(SSTf, nan=0.0), 0.0))
Pann_s = coarsen(P_earth)
f_land_row = land.mean(1)
dphi = np.radians(180.0 / SROW); dlam = np.radians(360.0 / SCOL)
dy = R_M * dphi; dx = R_M * np.maximum(np.cos(np.radians(lat_s)), 5e-3) * dlam
CA_s = (R_M ** 2) * dlam * (np.sin(np.radians(lat_s + 90.0 / SROW)) - np.sin(np.radians(lat_s - 90.0 / SROW)))
AR_s = np.repeat(CA_s[:, None], SCOL, 1)

# ---- monthly temperature, same operator and pinning as ebm_2d / L6 ---------------------------
idx = np.arange(SROW * SCOL).reshape(SROW, SCOL)
rows, cols, vals = [], [], []
for i in range(SROW):
    for j in range(SCOL):
        k = idx[i, j]; diag = LAM_AIR
        uu, vv = u_s[i, j], v_s[i, j]
        if uu > 0:
            c = uu / dx[i]; diag += c; rows.append(k); cols.append(idx[i, (j - 1) % SCOL]); vals.append(-c)
        elif uu < 0:
            c = -uu / dx[i]; diag += c; rows.append(k); cols.append(idx[i, (j + 1) % SCOL]); vals.append(-c)
        if vv > 0 and i + 1 < SROW:
            c = vv / dy; diag += c; rows.append(k); cols.append(idx[i + 1, j]); vals.append(-c)
        elif vv < 0 and i - 1 >= 0:
            c = -vv / dy; diag += c; rows.append(k); cols.append(idx[i - 1, j]); vals.append(-c)
        rows.append(k); cols.append(k); vals.append(diag)
print("factorising the air operator ...")
lu = splu(sparse.csc_matrix((vals, (rows, cols)), shape=(SROW * SCOL, SROW * SCOL)))

n_t = rec_oc.shape[1]
phases = np.linspace(0, n_t, N_PHASE, endpoint=False).astype(int)
T_ph = np.zeros((N_PHASE, SROW, SCOL))
for p, ti in enumerate(phases):
    po, pl = rec_oc[:, ti], rec_ld[:, ti]
    seas = np.interp(lat_s, lat_z, po - rec_oc.mean(1))
    base_o = np.where(np.isfinite(sst_s) & oc_s, sst_s + seas[:, None], np.interp(lat_s, lat_z, po)[:, None])
    T_loc = np.where(oc_s, base_o,
                     np.interp(lat_s, lat_z, pl)[:, None] - LAPSE_C_PER_KM * ELEV_S)
    th = lu.solve((LAM_AIR * T_loc).ravel()).reshape(SROW, SCOL)
    fl = np.interp(lat_s, LAT[::-1], f_land_row[::-1])
    tgt = fl * np.interp(lat_s, lat_z, pl) + (1 - fl) * np.interp(lat_s, lat_z, po)
    T_ph[p] = th - (th.mean(1) - tgt)[:, None]
print("   %d phases solved  [%.0fs]" % (N_PHASE, time.time() - t0))

mon_f = (np.arange(N_MON) + 0.5) * (N_PHASE / N_MON)
ext = np.concatenate([T_ph, T_ph[:1]], 0)
T_mon = np.empty((N_MON, SROW, SCOL))
for m in range(N_MON):
    f = mon_f[m]; i0 = int(np.floor(f)); i1 = min(i0 + 1, N_PHASE); w = f - np.floor(f)
    T_mon[m] = (1 - w) * ext[i0] + w * ext[i1]

# ---- Koppen ----------------------------------------------------------------------------------
T_cold, T_warm, T_ann = T_mon.min(0), T_mon.max(0), T_mon.mean(0)
n_warm = (T_mon >= T_GROW).sum(0)

HALF = N_MON // 2                                     # contiguous warmer half-year, per cell
roll_mean = np.stack([np.concatenate([T_mon, T_mon], 0)[s:s + HALF].mean(0) for s in range(N_MON)])
start = roll_mean.argmax(0)
summer = np.zeros((N_MON, SROW, SCOL), bool)
for s in range(N_MON):
    m = start == s
    if not m.any():
        continue
    for k in range(HALF):
        summer[(s + k) % N_MON] |= m
winter = ~summer
P_sum = np.where(summer, P_mon, 0).sum(0)
P_win = np.where(winter, P_mon, 0).sum(0)
f_sum = P_sum / np.maximum(P_sum + P_win, 1e-9)
Pth = 20.0 * T_ann + np.where(f_sum >= 0.7, 280.0, np.where(f_sum >= 0.3, 140.0, 0.0))

hi = np.where(summer, P_mon, -1e9).max(0); lo_s = np.where(summer, P_mon, 1e9).min(0)
hi_w = np.where(winter, P_mon, -1e9).max(0); lo_w = np.where(winter, P_mon, 1e9).min(0)

arid = Pann_s < Pth
polar = T_warm < T_GROW
trop = (T_cold >= T_TROP) & ~arid & ~polar
temp = (T_cold >= T_CD) & (T_cold < T_TROP) & (T_warm >= T_GROW) & ~arid
cont = (T_cold < T_CD) & (T_warm >= T_GROW) & ~arid

LEG, code = {}, np.zeros((SROW, SCOL), np.int16)
def put(name, mask):
    if name not in LEG:
        LEG[name] = len(LEG) + 1
    code[mask & land_s & (code == 0)] = LEG[name]

# A
put("Af", trop & (lo_s >= 60) & (lo_w >= 60))
put("Am", trop & (np.minimum(lo_s, lo_w) >= (100 - Pann_s / 25.0)))
put("Aw", trop)
# B
desert = arid & (Pann_s < Pth / 2.0)
put("BWh", desert & (T_ann >= T_TROP)); put("BWk", desert & (T_ann < T_TROP))
put("BSh", arid & (T_ann >= T_TROP)); put("BSk", arid)
# C / D
dry_sum = (lo_s < 40) & (hi_w > 3 * np.maximum(lo_s, 1e-9))
dry_win = (lo_w < np.maximum(hi / 10.0, 1e-9)) & (hi > 10 * np.maximum(lo_w, 1e-9))
for base, sel in (("C", temp), ("D", cont)):
    for second, smask in (("s", dry_sum), ("w", dry_win & ~dry_sum), ("f", ~dry_sum & ~dry_win)):
        m0 = sel & smask
        put(base + second + "a", m0 & (T_warm >= T_HOT))
        put(base + second + "b", m0 & (T_warm < T_HOT) & (n_warm >= N_WARM_B))
        if base == "D":
            put(base + second + "d", m0 & (n_warm < N_WARM_B) & (T_cold < T_SEV))
        put(base + second + "c", m0)
# E
put("ET", polar & (T_warm >= 0.0)); put("EF", polar)

W_ = np.where(land_s, AR_s, 0.0); TOT = W_.sum()
def frac(mask):
    return 100.0 * float((W_ * mask).sum() / TOT)
main = {k: sum(frac(code == v) for kk, v in LEG.items() if kk[0] == k) for k in "ABCDE"}

print("\n--- main classes, area-weighted over land ---")
print("   %-6s %8s %8s %8s" % ("class", "v23 %", "canon", "delta"))
for k in "ABCDE":
    print("   %-6s %8.1f %8.1f %+8.1f" % (k, main[k], CANON[k], main[k] - CANON[k]))
print("   (v12 reported A 28.0 B 39.4 C 16.7 D 5.1 E 10.7 on the uncorrected bases)")

groups = {"true desert (BW)": ["BWh", "BWk"], "steppe (BS)": ["BSh", "BSk"],
          "tropical (A)": [k for k in LEG if k[0] == "A"],
          "subtropical (Cfa/Cwa/Csa)": ["Cfa", "Cwa", "Csa"],
          "oceanic (Cfb/Cfc/Cwb/Csb)": ["Cfb", "Cfc", "Cwb", "Csb"],
          "continental (D)": [k for k in LEG if k[0] == "D"],
          "tundra/ice (E)": ["ET", "EF"]}
print("\n--- the groupings that matter to the setting ---")
for g, ks in groups.items():
    f = sum(frac(code == LEG[k]) for k in ks if k in LEG)
    print("   %-28s %6.1f%%" % (g, f))

print("\n--- every class present ---")
rows_out = sorted(((frac(code == v), k) for k, v in LEG.items()), reverse=True)
for f, k in rows_out:
    if f >= 0.05:
        print("   %-6s %6.2f%%" % (k, f))

def up(a, order=0):
    z = ndimage.zoom(a, (NROW / SROW, NCOL / SCOL), order=order, mode="nearest")[:NROW, :NCOL]
    if z.shape != (NROW, NCOL):
        z = np.pad(z, [(0, NROW - z.shape[0]), (0, NCOL - z.shape[1])], mode="edge")
    return z

np.savez_compressed("l7_koppen_%s.npz" % TAG, code=up(code).astype(np.int16),
                    legend=np.array(json.dumps(LEG)), T_month=T_mon.astype(np.float32),
                    T_cold=T_cold.astype(np.float32), T_warm=T_warm.astype(np.float32),
                    T_ann=T_ann.astype(np.float32), n_warm_months=n_warm.astype(np.int16),
                    P_threshold=Pth.astype(np.float32), summer_fraction=f_sum.astype(np.float32),
                    _meta=np.array(["L7 v23. Earth-standard Koppen thresholds. Aridity compares "
                                    "P per 360 Earth days against the unmodified Earth PET "
                                    "threshold (v12 compared a 620-day total, making the planet "
                                    "look 1.72x wetter). Month counts are absolute 30-Earth-day "
                                    "months, so '4 months above 10 C' is a 120-day growing "
                                    "season as Koppen intended."]))
json.dump(dict(tag=TAG, months_per_year=N_MON, month_days=MONTH_DAYS,
               main_classes={k: round(main[k], 1) for k in "ABCDE"},
               canon=CANON, delta={k: round(main[k] - CANON[k], 1) for k in "ABCDE"},
               v12_reported={"A": 28.0, "B": 39.4, "C": 16.7, "D": 5.1, "E": 10.7},
               groups={g: round(sum(frac(code == LEG[k]) for k in ks if k in LEG), 1)
                       for g, ks in groups.items()},
               classes={k: round(frac(code == v), 2) for k, v in LEG.items()}),
          open("l7_koppen_%s_report.json" % TAG, "w"), indent=2)
print("\nwrote l7_koppen_%s.npz  [%.0fs]" % (TAG, time.time() - t0))
