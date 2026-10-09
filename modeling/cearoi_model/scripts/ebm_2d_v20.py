"""
ebm_2d_v20.py -- the 2-D temperature field, DERIVED, replacing an inherited one.

WHAT THIS REPLACES, AND WHY IT MATTERS

Through v18 the 2-D annual field was built like this, inside ebm_v17.py:

    T_old = np.load("l5_winds_v16.npz")["T"]            # <- v16
    T2 = interp(T_annual_zonal) + (T_old - T_old_zonal) # <- v17 zonal mean, v16 pattern

The zonal profile was current; the LONGITUDINAL pattern -- every land-sea contrast, every
continental interior, the whole reason the field is 2-D rather than 1-D -- was inherited from
the previous version and never re-derived. Everything downstream consumed it: L5 winds, the
ocean solve, the thermocline, both SST terms. v16's calibration is not v17's (different
alpha_warm, different A, an ocean heat term v16 did not have), so the pattern and the profile
it was pasted onto came from two different planets.

That is the specific failure mode this file exists to end: REUSING A FIELD FROM AN EARLIER
VERSION BECAUSE IT IS THERE, rather than deriving it from the version actually being built.

THE AIR NEVER SAW THE OCEAN. A second gap, found when the land climate was finally computed:
the local equilibrium over water was the EBM's ZONAL ocean profile, so the air above the three
walled seas knew nothing about the sector warming the whole ocean chain exists to produce. At
L/P in winter the SST field says the water is +1.46 C; the air field was solving over water at
-4.51 C. Every land temperature downstream inherited that, which is why the first pass at the
coastal climate came back continental with a -9.7 C coldest month on a coast whose sea does
not freeze.

That is the single link between the ocean work and habitability, and it was missing. The ocean
side of the local equilibrium is now the SST FIELD itself, carried through the season as

    T_local(ocean, t) = SST_annual(x,y) + [rec_oc(lat,t) - rec_oc(lat)_annual]

-- this version's own SST where the water is, with the zonal seasonal cycle riding on top.
Land is unchanged. Rows are still pinned to the EBM's area-weighted zonal mean, so the sector
ANOMALY passes through while the zonal mean stays the EBM's.

HOW THE PATTERN IS DERIVED INSTEAD

The EBM already solves two seasonal cycles per latitude on the same calibration -- one with
the ocean's heat capacity, one with the land's. Those give the LOCAL equilibrium a column
would reach with no horizontal transport: rec_oc over water, rec_ld over land. What turns
that into a real temperature field is the atmosphere moving air across coastlines, so that is
what gets solved, with the same operator used for the ocean in l4_advect_relax_v18:

    u_air . grad(theta) + lambda_air . theta = lambda_air . T_local

upwind on the 40 km grid, using this iteration's OWN wind field. Maritime air carried inland
warms the winter interior and cools the summer interior, decaying with distance from the
coast -- which is continentality, derived rather than assumed.

lambda_air IS EARTH-CALIBRATED, and stated: maritime influence e-folds roughly 900 km inland
on Earth at a mean mid-latitude wind near 10 m/s, so lambda_air = U_REF / L_MAR. Cearoi's own
winds then set how far that reaches on this planet, which is the point of calibrating a rate
rather than copying a distance.

THE ZONAL MEAN IS PINNED TO THE RIGHT TARGET -- and the first run of this file got that
wrong. Each season's rows were pinned to the OCEAN seasonal profile, which is the correct
target only for a row that is all ocean. On rows carrying continents the offset reached
17 C, and it did not shift the row uniformly in a harmless way: it destroyed the land-sea
structure the solve had just produced, so continentality came out at 1.6 C near the coast and
NEGATIVE inland, i.e. interiors with a smaller annual range than the shore. The target for a
season is the AREA-WEIGHTED blend of the land and ocean profiles at that latitude, which is
what the row actually contains. Corrected below, and the land fraction used is computed from
the mask rather than assumed.

THE ZONAL MEAN IS NOT TOUCHED. The EBM's diffusion term D already carries the planet's
poleward transport; this solve must only REDISTRIBUTE heat around each latitude circle, never
change how much crossed it. So each row is offset back onto the EBM's own T_annual_zonal
after the solve, and the offset applied is reported. Same discipline as Q' against Q_zonal,
and for the same reason: a 2-D field that quietly changes the zonal mean is double counting
the transport the 1-D model already did.

THIS ALSO ADDRESSES THE 66 C LAND AMPLITUDE (REBUILD_RISKS item 2). The zonal EBM gives land
a 66 C annual range at 60N because a 1-D column with a small heat capacity and no maritime
advection has nothing to moderate it. That was flagged for the L6 rebuild as needing v12's
16_ocean_land_advection.py and 17_continental_summer_heating.py carried forward. It is fixed
here instead, by the mechanism itself rather than by two correction scripts bolted on: air
that has crossed a coast carries the ocean's amplitude inland with it.


VERSION NOTE (v20): physics unchanged from v19; re-run on the v20 chain, whose sink field
is solved in sea_temperature_v20.py with the inflow as a boundary condition and the
overturning limb added to the velocity field. B_sea = 15 W/m2/K, the value at which sill
hydraulics and basin absorption agree (1.23 vs 1.27 PW).
"""
import json, os, sys, time
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu

t0 = time.time()
R_M = 6530.0 * 1.60934 * 1000.0
NROW, NCOL = 2625, 5250
SROW, SCOL = 656, 1312
T_FREEZE = -1.9
RHO_W = 1027.0
U_REF, L_MAR_KM = 10.0, 900.0              # Earth calibration for maritime penetration
LAMBDA_AIR = U_REF / (L_MAR_KM * 1000.0)
EBM_NPZ = sys.argv[1] if len(sys.argv) > 1 else "ebm_v17.npz"
WIND_NPZ = sys.argv[2] if len(sys.argv) > 2 else "l5_winds_v17.npz"
OUT = sys.argv[3] if len(sys.argv) > 3 else "ebm2d_v20.npz"

print("=" * 78)
print("2-D TEMPERATURE FIELD, DERIVED  (%s + %s -> %s)" % (EBM_NPZ, WIND_NPZ, OUT))
print("=" * 78)
print("lambda_air = U_ref/L_mar = %.1f m/s / %.0f km = %.3e /s  (tau = %.1f d)"
      % (U_REF, L_MAR_KM, LAMBDA_AIR, 1 / LAMBDA_AIR / 86400))

land = np.load("g9_land_v11b.npy"); ocean = ~land
E = np.load(EBM_NPZ)
lat_z = E["lat_zonal"].astype(np.float64)
T_ann_z = E["T_annual_zonal"].astype(np.float64)
rec_oc = E["T_ocean_seasonal"].astype(np.float64)
rec_ld = E["T_land_seasonal"].astype(np.float64)
W = np.load(WIND_NPZ)
u_air, v_air = W["u"].astype(np.float64), W["v"].astype(np.float64)

LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)

# season indices: winter and summer of the NORTHERN hemisphere, taken from the ocean record
n_t = rec_oc.shape[1]
i_north = int(np.argmin(np.abs(lat_z - 60)))
t_win = int(np.argmin(rec_oc[i_north])); t_sum = int(np.argmax(rec_oc[i_north]))
print("season indices from the 60N ocean cycle: winter %d, summer %d of %d" % (t_win, t_sum, n_t))

def zonal_to_grid(prof):
    return np.interp(LAT, lat_z, prof)

# land fraction per row: what mixture of the two local profiles a latitude circle actually is
f_land_row = land.mean(1)

def blended_zonal(idx=None):
    """Area-weighted local zonal mean for a season -- the correct pin target for a row."""
    if idx is None:
        po, pl = rec_oc.mean(1), rec_ld.mean(1)
    else:
        po, pl = rec_oc[:, idx], rec_ld[:, idx]
    return f_land_row * zonal_to_grid(pl) + (1.0 - f_land_row) * zonal_to_grid(po)

SST_NPZ = sys.argv[4] if len(sys.argv) > 4 else os.environ.get("SSTF", "")
SST = None
if SST_NPZ:
    SST = np.load(SST_NPZ)["sst"].astype(np.float64)
    SST = np.where(ocean & np.isfinite(SST), SST, np.nan)
    print("ocean-side local equilibrium taken from %s (the air sees the sector warming)" % SST_NPZ)
else:
    print("ocean-side local equilibrium is the ZONAL ocean profile -- the air cannot see any "
          "sector warming. This is the v19 behaviour and is wrong wherever the ocean is not zonal.")

# local (no-transport) equilibrium for each season: ocean capacity over water, land over land
def T_local(idx=None):
    if idx is None:
        po, pl = rec_oc.mean(1), rec_ld.mean(1)
    else:
        po, pl = rec_oc[:, idx], rec_ld[:, idx]
    base_o = zonal_to_grid(po)[:, None]
    if SST is not None:
        seas = zonal_to_grid(po - rec_oc.mean(1))[:, None]        # zonal seasonal cycle only
        base_o = np.where(np.isfinite(SST), SST + seas, base_o)
    return np.where(ocean, base_o, zonal_to_grid(pl)[:, None])

def coarsen(a):
    b = a[: (NROW // SROW) * SROW, : (NCOL // SCOL) * SCOL]
    return b.reshape(SROW, NROW // SROW, SCOL, NCOL // SCOL).mean((1, 3))

lat_s = coarsen(np.repeat(LAT[:, None], NCOL, 1))[:, 0]
u_s, v_s = coarsen(u_air), coarsen(v_air)
valid = np.ones((SROW, SCOL), bool)          # the atmosphere has no coastline
dphi = np.radians(180.0 / SROW); dlam = np.radians(360.0 / SCOL)
dy = R_M * dphi
dx = R_M * np.maximum(np.cos(np.radians(lat_s)), 5e-3) * dlam

print("wind field advecting the air: |u| p50 %.1f  p90 %.1f  max %.1f m/s"
      % (*np.percentile(np.hypot(u_s, v_s), [50, 90]), np.hypot(u_s, v_s).max()))

# ---- one upwind operator, reused for every season -------------------------------------------
idx_map = np.arange(SROW * SCOL).reshape(SROW, SCOL)
rows, cols, vals = [], [], []
for i in range(SROW):
    for j in range(SCOL):
        k = idx_map[i, j]
        diag = LAMBDA_AIR
        u, v = u_s[i, j], v_s[i, j]
        if u > 0:
            c = u / dx[i]; diag += c; rows.append(k); cols.append(idx_map[i, (j - 1) % SCOL]); vals.append(-c)
        elif u < 0:
            c = -u / dx[i]; diag += c; rows.append(k); cols.append(idx_map[i, (j + 1) % SCOL]); vals.append(-c)
        if v > 0:
            if i + 1 < SROW:
                c = v / dy; diag += c; rows.append(k); cols.append(idx_map[i + 1, j]); vals.append(-c)
        elif v < 0:
            if i - 1 >= 0:
                c = -v / dy; diag += c; rows.append(k); cols.append(idx_map[i - 1, j]); vals.append(-c)
        rows.append(k); cols.append(k); vals.append(diag)
A = sparse.csc_matrix((vals, (rows, cols)), shape=(SROW * SCOL, SROW * SCOL))
print("factorising %d x %d, %d nonzeros ..." % (A.shape[0], A.shape[1], A.nnz))
lu = splu(A)

def solve_season(idx, name, target_zonal):
    Tl = T_local(idx)
    Tl_s = coarsen(Tl)
    th = lu.solve((LAMBDA_AIR * Tl_s).ravel()).reshape(SROW, SCOL)
    lo, hi = float(Tl_s.min()), float(Tl_s.max())
    ok = (th.min() >= lo - 1e-6) and (th.max() <= hi + 1e-6)
    # upsample, then offset each row back onto the EBM's own zonal mean
    T2 = ndimage.zoom(th, (NROW / SROW, NCOL / SCOL), order=1, mode="nearest")
    T2 = T2[:NROW, :NCOL]
    if T2.shape != (NROW, NCOL):
        T2 = np.pad(T2, [(0, NROW - T2.shape[0]), (0, NCOL - T2.shape[1])], mode="edge")
    off = T2.mean(1) - target_zonal
    T2 = T2 - off[:, None]
    print("   %-8s theta in [%+.1f, %+.1f] vs local [%+.1f, %+.1f] -> %s | zonal offset "
          "removed: mean %+.2f max %+.2f C"
          % (name, th.min(), th.max(), lo, hi,
             "max principle holds" if ok else "VIOLATED", off.mean(), np.abs(off).max()))
    return T2

print("\n--- solving ---")
# annual is pinned to the EBM's own solved profile; the seasons to the area-weighted blend
T = solve_season(None, "annual", zonal_to_grid(T_ann_z))
T_win = solve_season(t_win, "winter", blended_zonal(t_win))
T_sum = solve_season(t_sum, "summer", blended_zonal(t_sum))
T_winter = np.where(ocean, np.maximum(T_win, T_FREEZE), T_win)

# ---- continentality check, which is the whole point ------------------------------------------
print("\n--- continentality: annual range (summer - winter), land only ---")
# INVARIANT 1: spherical distance via a KD-tree on 3-D unit vectors, never
# distance_transform_edt on a lat/lon raster (wrong by 1/cos(lat) -- a factor of two at 60).
from scipy.spatial import cKDTree
def _vec(la, lo):
    p, l = np.radians(la), np.radians(lo)
    return np.stack([np.cos(p) * np.cos(l), np.cos(p) * np.sin(l), np.sin(p)], -1)
STEP = 5                                    # subsample the coast; 40 km is finer than we need
oc_r, oc_c = np.nonzero(ocean[::STEP, ::STEP])
tree = cKDTree(_vec(LAT[::STEP][oc_r], LON[::STEP][oc_c]))
ld_r, ld_c = np.nonzero(land[::STEP, ::STEP])
chord, _ = tree.query(_vec(LAT[::STEP][ld_r], LON[::STEP][ld_c]), k=1)
d_sub = np.zeros(land[::STEP, ::STEP].shape)
d_sub[ld_r, ld_c] = 2.0 * R_M * np.arcsin(np.clip(chord / 2.0, 0, 1)) / 1000.0
d2o = ndimage.zoom(d_sub, (NROW / d_sub.shape[0], NCOL / d_sub.shape[1]), order=1,
                   mode="nearest")[:NROW, :NCOL]
if d2o.shape != (NROW, NCOL):
    d2o = np.pad(d2o, [(0, NROW - d2o.shape[0]), (0, NCOL - d2o.shape[1])], mode="edge")
# t_win and t_sum are NORTHERN winter and summer, so in the southern hemisphere they are the
# other way round. The annual RANGE is the magnitude of the difference either way -- taking
# the signed difference globally mixed the hemispheres and reported negative ranges inland.
rng = np.abs(T_sum - T_win)
# CONTROLLED FOR LATITUDE. Binning by inland distance alone mixes a 2,000-km-inland tropical
# interior (small seasonal range) with a 200-km-inland polar coast (large one), and reported
# the range FALLING inland -- the opposite of continentality. The signal only appears once the
# latitude band is held fixed.
BINS = ((0, 200), (200, 500), (500, 1000), (1000, 2000), (2000, 99999))
print("   %-10s" % "lat band" + "".join("%10s" % ("%d-%dkm" % (a, min(b, 9999))) for a, b in BINS))
for lo_d, hi_d, nm_b in ((20, 40, "20-40"), (40, 55, "40-55"), (55, 65, "55-65"), (65, 80, "65-80")):
    cells = []
    for a, b in BINS:
        m = (land & (np.abs(LAT[:, None]) >= lo_d) & (np.abs(LAT[:, None]) < hi_d)
             & (d2o >= a) & (d2o < b))
        cells.append("%10.1f" % rng[m].mean() if m.sum() > 500 else "%10s" % "-")
    print("   %-10s" % nm_b + "".join(cells))
print("   Earth 40-55N: Bergen 15 (coast) | Warsaw 22 (~500 km) | Moscow 28 (~900 km) | Omsk 38")
print("   Cearoi should run somewhat HIGHER than Earth at the same distance: the year is 1.70x")
print("   longer, so the ocean's seasonal amplitude (capacity-limited, ~1/omega) scales with it,")
print("   while land (already near radiative equilibrium) barely moves. A ~1.2-1.6x ratio is")
print("   the expected signature, not a fault.")
m60 = land & (np.abs(LAT[:, None]) > 55) & (np.abs(LAT[:, None]) < 65)
print("   at 55-65 deg, land: mean range %.1f C   (the 1-D zonal EBM gave 66 C)" % rng[m60].mean())
print("   Earth for scale: coastal Bergen 15, Warsaw 22, Moscow 28, Yakutsk 62")

def sigma_of(T_):
    a, b, c = 5.2e-5, 8.1e-6, -5.4e-8
    F = lambda t: a * t + b * t ** 2 / 2 + c * t ** 3 / 3
    return RHO_W * (F(30.0) - F(np.clip(T_, -2.0, 32.0)))
sig_w = np.where(ocean, sigma_of(T_winter), np.nan)
frac = float((T_winter[ocean] <= T_FREEZE + 0.05).mean())
print("\n   winter sea-ice cover %.1f%% of ocean" % (100 * frac))

np.savez_compressed(OUT, T=T.astype(np.float32), T_winter=T_winter.astype(np.float32),
                    T_summer=T_sum.astype(np.float32), sigma_winter=sig_w.astype(np.float32),
                    lat_zonal=lat_z.astype(np.float32),
                    T_annual_zonal=T_ann_z.astype(np.float32),
                    T_ocean_seasonal=rec_oc.astype(np.float32),
                    T_land_seasonal=rec_ld.astype(np.float32),
                    f_ice_zonal=E["f_ice_zonal"], albedo_zonal=E["albedo_zonal"],
                    _meta=np.array(["v19 2-D field DERIVED from this version's own zonal EBM "
                                    "solves plus an atmospheric advection-relaxation on this "
                                    "version's own winds. Replaces the v16 longitudinal pattern "
                                    "that v17/v18 inherited. Zonal mean pinned to the EBM's "
                                    "T_annual_zonal so the 1-D transport is not double counted."]))
json.dump(dict(lambda_air=LAMBDA_AIR, tau_days=round(1 / LAMBDA_AIR / 86400, 2),
               U_ref=U_REF, L_maritime_km=L_MAR_KM,
               land_range_55_65=round(float(rng[m60].mean()), 1),
               winter_ice_frac=round(frac, 4), source_ebm=EBM_NPZ, source_winds=WIND_NPZ),
          open(OUT.replace(".npz", "_report.json"), "w"), indent=2)
print("\nwrote %s  [%.0fs]" % (OUT, time.time() - t0))
