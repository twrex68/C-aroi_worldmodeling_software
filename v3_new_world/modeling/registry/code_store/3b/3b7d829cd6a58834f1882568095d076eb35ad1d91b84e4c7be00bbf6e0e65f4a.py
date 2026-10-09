"""
coast_climate_v20.py -- what the four northern coasts are like ON LAND.

Every number this project has argued about so far is sea surface temperature. Habitability is
decided on land, by three things SST does not directly give: the coldest month, the warmest
month, and how many months are warm enough to grow anything. Those are also what Koppen keys
on, so this is the last check before L6/L7 rather than a restatement of the SST result.

The ocean side of the local equilibrium is THIS VERSION'S SST FIELD, not the zonal ocean
profile. Solving it the other way -- which is what the chain did through v19 -- puts the air
above L/P at -4.51 C in winter while its own SST field says +1.46, and every land temperature
inherits the error. A first run of this file did exactly that and reported the coast as
continental with a -9.7 C coldest month.

METHOD. The 2-D field is solved the same way ebm_2d_v20 solves annual/winter/summer -- an
atmospheric advection-relaxation on this version's winds, with each row pinned to the EBM's
own area-weighted zonal mean -- but at N_PHASE points around the orbit instead of three, so a
real seasonal cycle exists at every land cell. One LU factorisation serves every phase.

MONTHS ARE 30 EARTH DAYS, per the author ruling: Cearoi's year is 620 Earth days, so it has
620/30 = 20.67 such months, NOT twelve. A twelfth of a Cearoi year is 51.7 days and would make
every Koppen month-count mean something different from what Koppen defined.

The land strip for each coast is land within COAST_KM of that coast's water box -- the ground
people would actually live on, not the water offshore.
"""
import json
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree

R_M = 6530.0 * 1.60934 * 1000.0
NROW, NCOL = 2625, 5250
SROW, SCOL = 656, 1312
U_REF, L_MAR_KM = 10.0, 900.0
LAMBDA_AIR = U_REF / (L_MAR_KM * 1000.0)
N_PHASE = 12
YEAR_DAYS, MONTH_DAYS = 620.0, 30.0
COAST_KM = 150.0

land = np.load("g9_land_v11b.npy"); ocean = ~land
E = np.load("ebm_zonal_v20.npz")
lat_z = E["lat_zonal"].astype(np.float64)
rec_oc = E["T_ocean_seasonal"].astype(np.float64)
rec_ld = E["T_land_seasonal"].astype(np.float64)
W = np.load("l5_winds_v20.npz")
SST = np.load("sst_overturning_v20.npz")["sst"].astype(np.float64)   # the air sees the sea
LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
def lb(a, b): return ((LON >= a) & (LON <= b)) if b > a else ((LON >= a) | (LON <= b))
def coarsen(a):
    b = a[: (NROW // SROW) * SROW, : (NCOL // SCOL) * SCOL]
    return b.reshape(SROW, NROW // SROW, SCOL, NCOL // SCOL).mean((1, 3))

lat_s = coarsen(np.repeat(LAT[:, None], NCOL, 1))[:, 0]
u_s, v_s = coarsen(W["u"].astype(np.float64)), coarsen(W["v"].astype(np.float64))
dphi = np.radians(180.0 / SROW); dlam = np.radians(360.0 / SCOL)
dy = R_M * dphi; dx = R_M * np.maximum(np.cos(np.radians(lat_s)), 5e-3) * dlam
f_land_row = land.mean(1)
oc_s = coarsen(ocean.astype(float)) > 0.5

print("=" * 78)
print("COAST CLIMATE v20 -- on land, %d phases, %.0f-Earth-day months (%.1f per year)"
      % (N_PHASE, MONTH_DAYS, YEAR_DAYS / MONTH_DAYS))
print("=" * 78)

idx = np.arange(SROW * SCOL).reshape(SROW, SCOL)
rows, cols, vals = [], [], []
for i in range(SROW):
    for j in range(SCOL):
        k = idx[i, j]; diag = LAMBDA_AIR
        u, v = u_s[i, j], v_s[i, j]
        if u > 0:
            c = u / dx[i]; diag += c; rows.append(k); cols.append(idx[i, (j - 1) % SCOL]); vals.append(-c)
        elif u < 0:
            c = -u / dx[i]; diag += c; rows.append(k); cols.append(idx[i, (j + 1) % SCOL]); vals.append(-c)
        if v > 0 and i + 1 < SROW:
            c = v / dy; diag += c; rows.append(k); cols.append(idx[i + 1, j]); vals.append(-c)
        elif v < 0 and i - 1 >= 0:
            c = -v / dy; diag += c; rows.append(k); cols.append(idx[i - 1, j]); vals.append(-c)
        rows.append(k); cols.append(k); vals.append(diag)
lu = splu(sparse.csc_matrix((vals, (rows, cols)), shape=(SROW * SCOL, SROW * SCOL)))
print("operator factorised; solving %d phases ..." % N_PHASE)

n_t = rec_oc.shape[1]
phases = np.linspace(0, n_t, N_PHASE, endpoint=False).astype(int)
stack = np.zeros((N_PHASE, NROW, NCOL), np.float32)
for p, ti in enumerate(phases):
    po, pl = rec_oc[:, ti], rec_ld[:, ti]
    seas = np.interp(LAT, lat_z, po - rec_oc.mean(1))[:, None]
    base_o = np.where(np.isfinite(SST), SST + seas, np.interp(LAT, lat_z, po)[:, None])
    Tl = np.where(ocean, base_o, np.interp(LAT, lat_z, pl)[:, None])
    th = lu.solve((LAMBDA_AIR * coarsen(Tl)).ravel()).reshape(SROW, SCOL)
    T2 = ndimage.zoom(th, (NROW / SROW, NCOL / SCOL), order=1, mode="nearest")[:NROW, :NCOL]
    if T2.shape != (NROW, NCOL):
        T2 = np.pad(T2, [(0, NROW - T2.shape[0]), (0, NCOL - T2.shape[1])], mode="edge")
    target = f_land_row * np.interp(LAT, lat_z, pl) + (1 - f_land_row) * np.interp(LAT, lat_z, po)
    stack[p] = (T2 - (T2.mean(1) - target)[:, None]).astype(np.float32)
print("   done")

# resample the phase series onto 30-Earth-day months
n_mon = int(round(YEAR_DAYS / MONTH_DAYS))
mon_phase = (np.arange(n_mon) + 0.5) * (N_PHASE / n_mon)

def months_at(mask):
    series = np.array([stack[p][mask].mean() for p in range(N_PHASE)])
    ext = np.r_[series, series[0]]
    return np.interp(mon_phase, np.arange(N_PHASE + 1), ext)

COASTS = [("L/P north fjord", 54.0, 59.3, 25.0, 78.0), ("Maris", 55.0, 69.6, 74.0, 116.5),
          ("Sironia", 53.0, 70.3, 330.0, 360.0), ("Kal Torith", 50.0, 72.4, 196.0, 227.4)]
def vec(la, lo):
    p, l = np.radians(la), np.radians(lo)
    return np.stack([np.cos(p) * np.cos(l), np.cos(p) * np.sin(l), np.sin(p)], -1)

print("\n%-18s %7s %8s %8s %8s %7s %7s  %s"
      % ("coast (land)", "annual", "coldest", "warmest", "range", "mo>=10", "mo>=0", "reads as"))
out = {}
for nm, la0, la1, lo0, lo1 in COASTS:
    box = np.zeros((NROW, NCOL), bool)
    box[np.ix_((LAT >= la0) & (LAT <= la1), lb(lo0, lo1))] = True
    water = box & ocean
    S = 5
    wr, wc = np.nonzero(water[::S, ::S])
    tree = cKDTree(vec(LAT[::S][wr], LON[::S][wc]))
    lr, lc = np.nonzero(land[::S, ::S] & box[::S, ::S])
    if lr.size == 0:
        continue
    ch, _ = tree.query(vec(LAT[::S][lr], LON[::S][lc]), k=1)
    d_km = 2 * R_M * np.arcsin(np.clip(ch / 2, 0, 1)) / 1000.0
    keep = d_km <= COAST_KM
    sub = np.zeros(land[::S, ::S].shape, bool); sub[lr[keep], lc[keep]] = True
    strip = np.zeros((NROW, NCOL), bool)
    strip[::S, ::S] = sub
    strip = ndimage.binary_dilation(strip, np.ones((S, S))) & land & box
    if strip.sum() < 200:
        continue
    mon = months_at(strip)
    cold, warm = float(mon.min()), float(mon.max())
    n10 = int((mon >= 10).sum()); n0 = int((mon >= 0).sum())
    if warm < 10: cls = "E  tundra"
    elif cold >= -3: cls = "C  temperate oceanic" if warm < 22 else "C  warm-summer"
    else: cls = "D  continental"
    out[nm] = dict(annual=round(float(mon.mean()), 2), coldest=round(cold, 2), warmest=round(warm, 2),
                   range=round(warm - cold, 2), months_ge10=n10, months_ge0=n0, koppen_T=cls,
                   cells=int(strip.sum()))
    print("%-18s %7.2f %8.2f %8.2f %8.2f %7d %7d  %s"
          % (nm, mon.mean(), cold, warm, warm - cold, n10, n0, cls))

print("\nEarth, same measures on 30-day months:")
print("   Bergen      annual 7.9  coldest  1.5  warmest 15.0  range 13.5  mo>=10  5  Cfb")
print("   Dublin      annual 9.8  coldest  5.3  warmest 15.6  range 10.3  mo>=10  5  Cfb")
print("   Edinburgh   annual 9.3  coldest  3.9  warmest 15.4  range 11.5  mo>=10  4  Cfb")
print("   Tromso      annual 3.5  coldest -3.5  warmest 12.4  range 15.9  mo>=10  3  Dfc/Cfc")
print("   Reykjavik   annual 5.0  coldest  0.1  warmest 11.2  range 11.1  mo>=10  2  Cfc")
print("   Anchorage   annual 2.8  coldest -8.3  warmest 15.2  range 23.5  mo>=10  4  Dfc")
print("\n   NOTE: Koppen letters here use TEMPERATURE criteria only. The precipitation letter")
print("   (f/s/w) and the full class need L6, which has not been run on this chain.")
json.dump(dict(n_phase=N_PHASE, month_days=MONTH_DAYS, months_per_year=n_mon,
               coast_strip_km=COAST_KM, coasts=out),
          open("coast_climate_v20.json", "w"), indent=2)
np.savez_compressed("coast_climate_v20.npz", T_phases=stack,
                    _meta=np.array(["v20 2-D air temperature at %d phases of the orbit, same "
                                    "operator and pinning as ebm_2d_v20." % N_PHASE]))
print("\nwrote coast_climate_v20.json / .npz")
