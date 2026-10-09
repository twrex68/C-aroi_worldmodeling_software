"""
l6_precip_v23.py -- L6 precipitation, rebuilt on the v23 chain.

WHAT THIS KEEPS FROM v12. The parametric decomposition, and the reasoning behind it
(derivations/01_l6_precipitation.md). A full moisture PDE was tried in v11 and produced 0 mm
interiors and 8000 mm windward coasts; Lagrangian back-trajectories were costed and rejected.
Both rejections still hold, and the project's goal -- a world defensible to a scientifically
aware reader, and coherent fields to hang a globe on -- does not need a moisture GCM.

    P = alpha * P_base(phi - phi_ITCZ) * f_moist * f_oro * f_ITCZ * f_sub * (1 + f_lake)

WHAT THIS CHANGES, and each one is on v12's own list of known limitations.

1. OCEANICITY IS DIRECTIONAL NOW. v12's f_oceanicity was `0.15 + 0.85 exp(-d_coast/5000km)`
   with d_coast from `distance_transform_edt` -- symmetric, so a continent's west and east
   coasts got identical moisture under a westerly. Its own limitation list put this first, and
   the coast-orientation finding of the v20 audit makes it untenable: we established that
   Cearoi's northern coasts are dry-ish BECAUSE the westerly runs along them rather than off
   the sea, and a symmetric oceanicity contradicts that directly.

   Moisture is now SOLVED, with the same upwind operator used for the ocean anomaly, the air
   temperature and the sea temperature:

       u . grad(M) + M/tau_rain = E(x,y)

   E is evaporation, which scales with saturation vapour pressure at the surface -- so THIS
   VERSION'S SST FIELD, including the three warm northern seas, is the moisture source. tau_rain
   is Earth-calibrated: global precipitable water 25 kg/m2 against global precipitation
   ~1000 mm/yr gives a vapour residence time of 9.1 days. Upwind discretisation makes the
   operator an M-matrix, so M is bounded and positive without a clamp.

   LAND RECYCLES ITS OWN RAIN, and leaving that out is what a first run got wrong: with
   evaporation over water only, 48.9% of land came out below 250 mm/yr -- a desert planet --
   because nothing resupplied an air mass once it crossed the coast. On Earth roughly 40% of
   continental precipitation is re-evaporated from the land surface and falls again inland
   (the continental recycling ratio). That is added as a source proportional to the local
   rainout, which is algebraically a longer decay over land:

       u . grad(M) + (1 - r) M/tau = E_ocean,    r = 0.40 over land, 0 over water

   so moisture penetrates 1/(1-r) = 1.67x further inland than rainout alone would allow. The
   sink rate is therefore per-cell, not a scalar.

   MOISTURE IS ALSO CONSUMED BY MOUNTAINS, and leaving that out left the asymmetry far too
   weak: a first run gave a windward/leeward mid-latitude coastal ratio of 1.20 against Earth's
   ~4 (Bergen 2250 mm, Stockholm 540, 500 km apart). Depletion by residence time alone has a
   decay length of U*tau ~ 13,000 km, which cannot tell a coast from its own hinterland. What
   actually dries a lee slope is rainout during forced ascent, so the sink carries it:

       lambda = (1 - r_land)/tau_rain  +  max(w_uplift, 0) / H_q,    H_q = 2.5 km

   the second term being the rate at which a column is lifted through its own moisture scale
   height. At the 0.05 m/s uplift cap that is a 500 km decay -- a real rain shadow, on the
   correct side, with no shadow parameter to tune. The uplift used for the sink is the annual
   mean, so one factorisation serves every phase; the per-phase uplift still drives f_oro.

   The result is asymmetric by construction: windward coasts wet, lee interiors dry, and a
   shore the wind runs along gets neither.

2. SPHERICAL DISTANCE. v12's `distance_transform_edt` on a lat/lon raster violates invariant 1
   (wrong by 1/cos(lat) -- a factor of two at 60 deg). The moisture solve has no distance term
   at all, and the lake term uses a KD-tree on 3-D unit vectors.

3. AIR DENSITY. Cearoi's surface air is 1.42 kg/m3 against Earth's 1.225, so a given uplift
   carries ~16% more moisture. v12 listed this as improvement #2 and never applied it; the
   orographic term now carries the factor explicitly.

4. THIRTY-EARTH-DAY MONTHS, per the author ruling. Cearoi's year is 620 Earth days, so it has
   20.67 of them, not twelve. Twelve phases are solved and resampled onto that calendar, so L7
   can count Koppen months without re-deriving anything.

5. MONSOON. v12 listed "no convective closure" as limitation #2 and it was still true through
   the first v23/v24 runs, with a consequence L7 made unmistakable: Csa (Mediterranean) covered
   14.2% of land where Earth's is 1-2%, and Cfa (humid subtropical) covered 0.3% where Earth's
   is 4-5%. EVERY subtropical margin on the planet was summer-dry, and no China, south-east US
   or southern Brazil analog existed anywhere.

   The mechanism absent is the seasonal land-sea thermal contrast. Land heats faster than water
   in summer; the thermal low draws moist maritime air inland; that air converges and rains. In
   winter the contrast reverses and the flow is offshore and dry. The index below is that
   statement and nothing more:

       dT      = T_land(x, y, phase) - T_ocean(nearest ocean cell, same phase)
       gate    = clip((dT - dT0) / dT_scale, -1, +1)      dT0 = 5 K, dT_scale = 15 K
       f_mon   = 1 + A_mon * gate * exp(-d_coast / L_mon) * min(M/M_ref, 1.2)

   dT IS THE LOCAL-EQUILIBRIUM CONTRAST, NOT THE SOLVED FIELD, and a first run got that wrong
   in a way worth recording. Reading dT off the solved air temperature gave a p90 of under 3 K,
   because the air solve has ALREADY coupled land to the upwind ocean before the index sees it
   -- that field is the response, not the forcing. The gate never opened, f_mon only ever
   suppressed, and the calibration then rescaled the whole planet by 1.85x to compensate. Read
   off the local equilibrium the contrast is 7-12 K at p90 and up to 29 K, which is the order
   Earth's monsoons run at (India in May-June sits 15-20 K above the Arabian Sea).

   SIGNED BUT ASYMMETRIC, so the same expression gives the wet summer and the dry winter, which
   is what makes a Cwa rather than just a wetter Csa -- but not with the same strength in both
   directions. A symmetric version (A = 2.0 either way) took B from 43% to 52% of land and true
   desert from 28% to 31%, because it cut winter precipitation by up to 85% everywhere land was
   cooler than the sea, which is most land in winter. The asymmetry is physical rather than
   convenient: the summer monsoon is MOIST convection, where latent heat release amplifies the
   circulation that produced it, while the winter monsoon is dry subsidence with no equivalent
   feedback. A_mon_dry is therefore 0.6 against A_mon_wet 2.0, with a floor at 0.4. Where a coast keeps its winter storm-track rain as well,
   the summer enhancement removes the dry-summer test and it becomes Cfa.

   Constants, Earth-calibrated and stated: dT0 = 5 K is the contrast below which no organised
   monsoon circulation forms; L_mon = 1500 km is the penetration of Earth's Indian monsoon;
   A_mon = 2.0 makes the wettest monsoon month about 3x the annual mean rate at the coast,
   against Earth's Indian monsoon delivering ~80% of its rain in four months.

   ONE HONEST LIMITATION, stated because it bounds what this can claim: L5 gives one annual
   wind field, so the winds do NOT reverse seasonally. A real monsoon reverses. What is modelled
   here is the thermal-contrast forcing and its precipitation consequence, not the reversal of
   the flow, and the moisture that feeds it still arrives along the annual-mean wind.

TWO ACCOUNTING BASES, because they differ by 1.7x and confusing them would wreck L7.
  * P_cearoi  -- millimetres per CEAROI year (620 Earth days). This is "how much rain falls
                 here", and it is what canon's 980.6 mm/yr land mean refers to, since v12
                 computed it over twelve months of a Cearoi year.
  * P_earthyr -- millimetres per 360 Earth days, the basis Koppen's thresholds are defined on.
                 P_earthyr = P_cearoi * 360/620 = 0.581 * P_cearoi.
Both are written to the output. L7 must use P_earthyr for every threshold.

HABITABILITY BIAS, logged per the standing ruling: P_base's mid-latitude storm-track peak is
1500 mm/yr against Earth's ~1000. Inherited from v12, where it was chosen to widen the C/Df
bands. Kept for continuity; it is the single largest thumb on the scale in this layer.
"""
import json, os, sys, time
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree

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
EARTH_YEAR_DAYS = 360.0
CANON_PANN = 980.6
TAU_RAIN_S = 9.1 * 86400.0          # Earth: 25 kg/m2 precipitable water / ~1000 mm/yr
RHO_A_CE, RHO_A_EARTH = 1.42, 1.225
ORO_CAP, ORO_AMP = 0.05, 0.8
L_LAKE_KM, LAKE_AMP = 300.0, 0.30
ITCZ_AMP = 17.0                      # from this chain's L5 run: envelope -17..+17
HADLEY_DESC = 21.3                   # Hadley terminus, L2/L5
M_FLOOR, M_CEIL = 0.15, 1.30
RECYCLE = 0.40                       # continental recycling ratio, Earth-calibrated
A_MON_WET, A_MON_DRY = 2.0, 0.6      # moist convection amplifies; dry subsidence does not
MON_FLOOR = 0.4
DT0_MON, DTS_MON, L_MON_KM = 5.0, 15.0, 1500.0   # monsoon: see the header
H_Q_M = 2500.0                       # moisture scale height: sets the orographic rainout rate

print("=" * 78)
print("L6 PRECIPITATION v23  (chain: %s)" % CH)
print("=" * 78)

land = np.load("g9_land_v11b.npy"); ocean = ~land
LAPSE_C_PER_KM = 6.5                 # environmental lapse rate, applied to the land side of
_elev_l = np.load("g9_elev_v13.npz")["elev"].astype(np.float64)   # the local equilibrium, as
ELEV_KM = np.where(land, np.maximum(_elev_l, 0.0) / 1000.0, 0.0)  # ebm_2d now does
wc = np.load("g9_water_class_v11b.npz")
wclass = wc[list(wc.keys())[0]]
lake = wclass == 2
elev = np.load("g9_elev_v13.npz")["elev"].astype(np.float64)
W = np.load(os.path.join(CH, "l5_winds_%s.npz" % CTAG))
SSTf = np.load(os.path.join(CH, "sst_overturning_%s.npz" % CTAG))["sst"].astype(np.float64)
E0 = np.load(os.path.join(CH, "ebm_zonal_%s.npz" % CTAG))
lat_z = E0["lat_zonal"].astype(np.float64)
rec_oc = E0["T_ocean_seasonal"].astype(np.float64)
rec_ld = E0["T_land_seasonal"].astype(np.float64)
u_f, v_f = W["u"].astype(np.float64), W["v"].astype(np.float64)

LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)

def coarsen(a):
    b = a[: (NROW // SROW) * SROW, : (NCOL // SCOL) * SCOL]
    return b.reshape(SROW, NROW // SROW, SCOL, NCOL // SCOL).mean((1, 3))

lat_s = coarsen(np.repeat(LAT[:, None], NCOL, 1))[:, 0]
oc_s = coarsen(ocean.astype(float)) > 0.5
land_s = ~oc_s
lake_s = coarsen(lake.astype(float)) > 0.3
u_s, v_s = coarsen(u_f), coarsen(v_f)
elev_s = np.maximum(coarsen(np.where(land, elev, 0.0)), 0.0)
ELEV_S = coarsen(ELEV_KM)
sst_s = coarsen(np.where(ocean, np.nan_to_num(SSTf, nan=0.0), 0.0))
f_land_row = land.mean(1)

dphi = np.radians(180.0 / SROW); dlam = np.radians(360.0 / SCOL)
dy = R_M * dphi
dx = R_M * np.maximum(np.cos(np.radians(lat_s)), 5e-3) * dlam
CA_s = (R_M ** 2) * dlam * (np.sin(np.radians(lat_s + 90.0 / SROW)) - np.sin(np.radians(lat_s - 90.0 / SROW)))
AR_s = np.repeat(CA_s[:, None], SCOL, 1)

# ---- one upwind operator per sink rate, reused for every phase -------------------------------
def upwind_lu(lam):
    """lam may be a scalar or a per-cell array (the moisture sink differs over land)."""
    lam_a = np.broadcast_to(np.asarray(lam, dtype=np.float64), (SROW, SCOL))
    idx = np.arange(SROW * SCOL).reshape(SROW, SCOL)
    rows, cols, vals = [], [], []
    for i in range(SROW):
        for j in range(SCOL):
            k = idx[i, j]; diag = lam_a[i, j]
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
    return splu(sparse.csc_matrix((vals, (rows, cols)), shape=(SROW * SCOL, SROW * SCOL)))

print("factorising the advection operators ...")
LAM_AIR = 10.0 / (900.0 * 1000.0)                # air: U_ref/L_maritime, as ebm_2d
LU_AIR = upwind_lu(LAM_AIR)
# terrain slope and the annual-mean uplift that sets the orographic rainout rate
elev_for_slope = np.maximum(coarsen(np.where(land, elev, 0.0)), 0.0)
_dhx = (np.roll(elev_for_slope, -1, 1) - np.roll(elev_for_slope, 1, 1)) / (2 * dx[:, None])
_dhy = np.zeros_like(elev_for_slope); _dhy[1:-1] = -(elev_for_slope[2:] - elev_for_slope[:-2]) / (2 * dy)
_w_up = np.where(land_s, u_s * _dhx + v_s * _dhy, 0.0)
LAM_ORO = np.maximum(_w_up, 0.0) / H_Q_M
LAM_MOIST = np.where(land_s, (1.0 - RECYCLE), 1.0) / TAU_RAIN_S + LAM_ORO
LU_MOIST = upwind_lu(LAM_MOIST)                  # residence + land recycling + orographic rainout
print("   orographic rainout rate: p50 %.2e  p90 %.2e  max %.2e /s over land "
      "(base %.2e) -> shortest decay %.0f km"
      % (*np.percentile(LAM_ORO[land_s], [50, 90]), LAM_ORO.max(), (1 - RECYCLE) / TAU_RAIN_S,
         10.0 / max(LAM_ORO.max(), 1e-12) / 1000.0))
print("   done  [%.0fs]" % (time.time() - t0))

def esat(T_c):
    """Saturation vapour pressure, hPa (Tetens). The only place temperature enters supply."""
    return 6.112 * np.exp(17.67 * T_c / (T_c + 243.5))

# ---- phases -----------------------------------------------------------------------------------
n_t = rec_oc.shape[1]
phases = np.linspace(0, n_t, N_PHASE, endpoint=False).astype(int)
i60 = int(np.argmin(np.abs(lat_z - 60)))
t_win = int(np.argmin(rec_oc[i60]))
# orbital angle of each phase, measured from northern winter, for the ITCZ position
ph_ang = 2 * np.pi * ((phases - t_win) % n_t) / n_t

def zonal(prof):
    return np.interp(lat_s, lat_z, prof)

def p_base(lat_arr, shift):
    la = np.abs(lat_arr - shift)
    p = 2500.0 * np.exp(-((lat_arr - shift) / 8.0) ** 2)
    # NO subtropical trough here. v12 subtracted 350 mm at |lat| 25 AND applied f_sub, which
    # halves precipitation at the Hadley descending latitude -- the same physics twice. With
    # 27% of Cearoi's land sitting in the 25-40 band (Earth: 21%), the double count drove that
    # band to a median of 213 mm against Earth's ~500 and made the world read as a desert
    # planet. Subsidence is f_sub's job and f_sub's alone.
    p += 1500.0 * np.exp(-((la - 50.0) / 16.0) ** 2)     # habitability-biased (Earth ~1000)
    p += 400.0 * np.exp(-((la - 62.0) / 10.0) ** 2)
    p += 500.0
    return np.clip(p, 50.0, 3500.0)

# terrain slope, once
dh_dx = (np.roll(elev_s, -1, 1) - np.roll(elev_s, 1, 1)) / (2 * dx[:, None])
dh_dy = np.zeros_like(elev_s); dh_dy[1:-1] = -(elev_s[2:] - elev_s[:-2]) / (2 * dy)

# lake proximity, spherical (invariant 1)
if lake_s.any():
    lr, lc = np.nonzero(lake_s)
    def vec(la, lo):
        p_, l_ = np.radians(la), np.radians(lo)
        return np.stack([np.cos(p_) * np.cos(l_), np.cos(p_) * np.sin(l_), np.sin(p_)], -1)
    lon_s = np.linspace(0, 360, SCOL, endpoint=False)
    tree = cKDTree(vec(lat_s[lr], lon_s[lc]))
    gr, gc = np.meshgrid(np.arange(SROW), np.arange(SCOL), indexing="ij")
    ch, _ = tree.query(vec(lat_s[gr.ravel()], lon_s[gc.ravel()]), k=1)
    d_lake_km = (2 * R_M * np.arcsin(np.clip(ch / 2, 0, 1)) / 1000.0).reshape(SROW, SCOL)
    f_lake = np.where(land_s, LAKE_AMP * np.exp(-d_lake_km / L_LAKE_KM), 0.0)
else:
    f_lake = np.zeros((SROW, SCOL))

# reference for f_moist: the mean over COASTAL LAND. P_base is an Earth-analog zonal profile
# that already describes a coastal climate, so a coast should come out near 1.0 and the
# interior should fall away from it. Normalising on the ocean mean instead put every coast at
# ~0.8 and drove half the land onto the floor.
coast_land = land_s & ndimage.binary_dilation(oc_s, np.ones((3, 3)))

# nearest ocean cell and its distance, spherical (invariant 1), computed once
lon_sv = np.linspace(0, 360, SCOL, endpoint=False)
def _vec(la, lo):
    p_, l_ = np.radians(la), np.radians(lo)
    return np.stack([np.cos(p_) * np.cos(l_), np.cos(p_) * np.sin(l_), np.sin(p_)], -1)
_or, _oc = np.nonzero(oc_s)
_tree = cKDTree(_vec(lat_s[_or], lon_sv[_oc]))
_gr, _gc = np.meshgrid(np.arange(SROW), np.arange(SCOL), indexing="ij")
_ch, _ci = _tree.query(_vec(lat_s[_gr.ravel()], lon_sv[_gc.ravel()]), k=1)
D_COAST_KM = (2 * R_M * np.arcsin(np.clip(_ch / 2, 0, 1)) / 1000.0).reshape(SROW, SCOL)
NEAR_OC = (_or[_ci].reshape(SROW, SCOL), _oc[_ci].reshape(SROW, SCOL))
MON_REACH = np.where(land_s, np.exp(-D_COAST_KM / L_MON_KM), 0.0)
print("   monsoon reach: %.1f%% of land within one e-folding (%.0f km) of a coast"
      % (100 * float((land_s & (D_COAST_KM < L_MON_KM)).sum() / land_s.sum()), L_MON_KM))

P_ph = np.zeros((N_PHASE, SROW, SCOL))
MON_ph = np.zeros((N_PHASE, SROW, SCOL))
M_ph = np.zeros((N_PHASE, SROW, SCOL))
M_REF = None
print("\nsolving %d phases ..." % N_PHASE)
for p, ti in enumerate(phases):
    po, pl = rec_oc[:, ti], rec_ld[:, ti]
    # surface temperature: same construction as ebm_2d -- ocean side from the SST field
    seas = zonal(po - rec_oc.mean(1))
    base_o = np.where(np.isfinite(sst_s) & oc_s, sst_s + seas[:, None], zonal(po)[:, None])
    T_loc = np.where(oc_s, base_o, zonal(pl)[:, None] - LAPSE_C_PER_KM * ELEV_S)
    th = LU_AIR.solve((LAM_AIR * T_loc).ravel()).reshape(SROW, SCOL)
    fl = np.interp(lat_s, LAT[::-1], f_land_row[::-1])      # land fraction of each solve row
    tgt = fl * zonal(pl) + (1.0 - fl) * zonal(po)
    T_s = th - (th.mean(1) - tgt)[:, None]

    # evaporation: saturation vapour pressure at the surface, water only (lakes included)
    Esrc = np.where(oc_s | lake_s, esat(np.clip(T_s, -2.0, 40.0)), 0.0)
    M = LU_MOIST.solve((Esrc / TAU_RAIN_S).ravel()).reshape(SROW, SCOL)
    M_ph[p] = M
    if M_REF is None:
        M_REF = float(np.nanmean(M[coast_land]))
        print("   M reference (coastal land, phase 0) = %.2f" % M_REF)

    shift = ITCZ_AMP * np.sin(ph_ang[p])
    pb = p_base(lat_s, shift)[:, None]
    f_moist = np.clip(M / max(M_REF, 1e-12), M_FLOOR, M_CEIL)
    uplift = (u_s * dh_dx + v_s * dh_dy) * (RHO_A_CE / RHO_A_EARTH)
    f_oro = np.where(land_s, 1.0 + ORO_AMP * np.clip(uplift, -ORO_CAP, ORO_CAP) / ORO_CAP, 1.0)
    # monsoon: signed land-sea thermal contrast, reaching inland, limited by moisture
    dT_ls = np.where(land_s, T_loc - T_loc[NEAR_OC], 0.0)
    gate = np.clip((dT_ls - DT0_MON) / DTS_MON, -1.0, 1.0)
    amp = np.where(gate >= 0, A_MON_WET, A_MON_DRY)
    f_mon = np.where(land_s,
                     1.0 + amp * gate * MON_REACH * np.minimum(M / max(M_REF, 1e-12), 1.2),
                     1.0)
    f_mon = np.maximum(f_mon, MON_FLOOR)
    MON_ph[p] = f_mon
    f_itcz = 1.0 + 1.5 * np.exp(-((lat_s[:, None] - shift) ** 2) / (2 * 6.0 ** 2))
    hi_n, hi_s = HADLEY_DESC + 0.3 * shift, -HADLEY_DESC + 0.3 * shift
    f_sub = np.clip(1.0 - 0.5 * (np.exp(-((lat_s[:, None] - hi_n) ** 2) / (2 * 7.0 ** 2))
                                 + np.exp(-((lat_s[:, None] - hi_s) ** 2) / (2 * 7.0 ** 2))), 0.1, 1.0)
    P_ph[p] = pb * f_moist * f_oro * f_itcz * f_sub * f_mon * (1.0 + f_lake)
    print("   phase %2d  ITCZ %+5.1f | M ocean %.1f land %.1f | dT_ls p90 %+5.1f | f_mon "
          "p10 %.2f p90 %.2f | P land %6.0f"
          % (p, shift, np.nanmean(M[oc_s]), np.nanmean(M[land_s]),
             np.percentile(dT_ls[land_s], 90), np.percentile(f_mon[land_s], 10),
             np.percentile(f_mon[land_s], 90), np.nanmean(P_ph[p][land_s])))

# ---- calibrate to canon on the CEAROI-year basis ----------------------------------------------
P_ann = P_ph.mean(0)
w = np.where(land_s, AR_s, 0.0)
alpha = CANON_PANN / (float((P_ann * w).sum() / w.sum()))
P_ann *= alpha; P_ph *= alpha
print("\ncalibration alpha = %.4f  -> land mean %.1f mm per Cearoi year (canon %.1f)"
      % (alpha, float((P_ann * w).sum() / w.sum()), CANON_PANN))
P_earth = P_ann * (EARTH_YEAR_DAYS / YEAR_DAYS)
print("   same field on the Koppen basis: %.1f mm per 360 Earth days (x%.3f)"
      % (float((P_earth * w).sum() / w.sum()), EARTH_YEAR_DAYS / YEAR_DAYS))

# ---- monthly, on 30-Earth-day months ----------------------------------------------------------
mon_phase = (np.arange(N_MON) + 0.5) * (N_PHASE / N_MON)
ext = np.concatenate([P_ph, P_ph[:1]], 0)
P_mon = np.empty((N_MON, SROW, SCOL))
for m in range(N_MON):
    f = mon_phase[m]; i0 = int(np.floor(f)) % (N_PHASE + 1); i1 = min(i0 + 1, N_PHASE)
    wgt = f - np.floor(f)
    P_mon[m] = (1 - wgt) * ext[i0] + wgt * ext[i1]
P_mon *= (MONTH_DAYS / YEAR_DAYS)        # mm in that 30-day month

# AREA-WEIGHTED, because cells shrink as cos(lat) and an unweighted count over-represents the
# poles. A first run reported 48.6% of land below 250 mm from a raw cell count; area-weighted
# the same field gives a figure a third lower. Invariant 2 applies to statistics, not just sums.
def wq(field, mask, qs):
    v = field[mask]; a = AR_s[mask]
    o = np.argsort(v); v, a = v[o], a[o]
    c = np.cumsum(a) / a.sum()
    return [float(np.interp(q / 100.0, c, v)) for q in qs]
def wfrac(cond, mask):
    return float(AR_s[mask & cond].sum() / AR_s[mask].sum())

print("\n--- distribution over land, AREA-WEIGHTED (mm per Cearoi year) ---")
ld = P_ann[land_s]
q10, q50, q90 = wq(P_ann, land_s, [10, 50, 90])
print("   p10 %5.0f  p50 %5.0f  p90 %5.0f  max %5.0f" % (q10, q50, q90, ld.max()))
print("   below 250: %4.1f%%   above 2000: %4.1f%%   (Earth land: ~33%% arid/semi-arid)"
      % (100 * wfrac(P_ann < 250, land_s), 100 * wfrac(P_ann > 2000, land_s)))

print("\n--- by latitude band, against Earth's land medians ---")
EARTH = {"0-10": 1800, "10-25": 700, "25-40": 500, "40-55": 650, "55-70": 450, "70-90": 200}
print("   %-9s %9s %9s %9s %10s" % ("band", "land %", "p50 mm", "Earth p50", "frac<250"))
for lo, hi in ((0, 10), (10, 25), (25, 40), (40, 55), (55, 70), (70, 90)):
    m = land_s & (np.abs(lat_s[:, None]) >= lo) & (np.abs(lat_s[:, None]) < hi)
    if m.sum() < 50:
        continue
    key = "%d-%d" % (lo, hi)
    print("   %-9s %8.1f%% %9.0f %9d %9.1f%%"
          % (key, 100 * AR_s[m].sum() / AR_s[land_s].sum(), wq(P_ann, m, [50])[0],
             EARTH[key], 100 * wfrac(P_ann < 250, m)))
print("   Cearoi carries 50%% of its land inside +-25 deg (Earth 28%%) and 23%% poleward of 40")
print("   (Earth 51%%), so a subtropical-heavy precipitation distribution is geography, not bias.")
print("\n--- the directional test v12 could not pass ---")
sm = ndimage.uniform_filter(land_s.astype(float), size=9)
gy, gx = np.gradient(sm); ox, oy = -gx, gy
n = np.hypot(ox, oy) + 1e-9; ox, oy = ox / n, oy / n
spd = np.hypot(u_s, v_s) + 1e-9
onsh = -(u_s * ox + v_s * oy) / spd
cst = land_s & (ndimage.binary_dilation(oc_s, np.ones((3, 3))))
band = cst & (np.abs(lat_s[:, None]) >= 35) & (np.abs(lat_s[:, None]) <= 65)
wet = band & (onsh >= 0.5); dry = band & (onsh <= -0.5)
print("   windward mid-latitude coast: %6.0f mm   (%d cells)" % (P_ann[wet].mean(), wet.sum()))
print("   leeward  mid-latitude coast: %6.0f mm   (%d cells)" % (P_ann[dry].mean(), dry.sum()))
print("   ratio %.2f  -- Earth: Bergen 2250 vs Stockholm 540 on the same band is ~4x"
      % (P_ann[wet].mean() / max(P_ann[dry].mean(), 1e-9)))
print("   a ratio near 1.0 would mean the field is still symmetric, which was v12's flaw.")

def up(a):
    z = ndimage.zoom(a, (NROW / SROW, NCOL / SCOL), order=1, mode="nearest")[:NROW, :NCOL]
    if z.shape != (NROW, NCOL):
        z = np.pad(z, [(0, NROW - z.shape[0]), (0, NCOL - z.shape[1])], mode="edge")
    return z.astype(np.float32)

np.savez_compressed("l6_precip_%s.npz" % TAG,
                    P_cearoi_year=up(P_ann), P_earth_year=up(P_earth),
                    P_month=P_mon.astype(np.float32), month_days=np.float32(MONTH_DAYS),
                    months_per_year=np.int32(N_MON), lat_solve=lat_s.astype(np.float32),
                    moisture=M_ph.mean(0).astype(np.float32), alpha=np.float32(alpha),
                    monsoon_index=MON_ph.astype(np.float32),
                    _meta=np.array(["L6 v23. Parametric hybrid with a SOLVED directional moisture "
                                    "term (upwind advection-depletion, tau=9.1 d, evaporation from "
                                    "this chain's SST). P_cearoi_year is mm per 620-Earth-day year "
                                    "and is what canon's 980.6 refers to; P_earth_year is mm per "
                                    "360 Earth days and is the basis L7 Koppen thresholds need. "
                                    "P_month is mm per 30-Earth-day month, %d months per year."
                                    % N_MON]))
json.dump(dict(tag=TAG, alpha=round(float(alpha), 4), canon_Pann=CANON_PANN,
               land_mean_cearoi_year=round(float((P_ann * w).sum() / w.sum()), 1),
               land_mean_earth_year=round(float((P_earth * w).sum() / w.sum()), 1),
               months_per_year=N_MON, month_days=MONTH_DAYS, tau_rain_days=9.1,
               p10_area_wt=round(q10, 0), p50_area_wt=round(q50, 0), p90_area_wt=round(q90, 0),
               frac_below_250_area_wt=round(wfrac(P_ann < 250, land_s), 3),
               frac_above_2000_area_wt=round(wfrac(P_ann > 2000, land_s), 3),
               windward_coast_mm=round(float(P_ann[wet].mean()), 0),
               leeward_coast_mm=round(float(P_ann[dry].mean()), 0),
               windward_leeward_ratio=round(float(P_ann[wet].mean() / max(P_ann[dry].mean(), 1e-9)), 2),
               habitability_bias="P_base mid-latitude peak 1500 mm/yr vs Earth ~1000, inherited "
                                 "from v12; widens the C/Df bands"),
          open("l6_precip_%s_report.json" % TAG, "w"), indent=2)
print("\nwrote l6_precip_%s.npz  [%.0fs]" % (TAG, time.time() - t0))
