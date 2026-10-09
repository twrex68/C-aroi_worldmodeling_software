"""
find_oceanic_coasts_v20.py -- where on Cearoi could a Norway actually be?

THE FINDING THIS FOLLOWS FROM. All four northern test coasts face NORTH, and the prevailing
wind in their band is zonal: onshore component 0.02, -0.03, 0.09, -0.01 -- the westerly runs
ALONG the shore, not off the sea. A warm sea offshore therefore warms the water, the harbours
and the fisheries, and is carried EAST along the coast rather than inland. That is why L/P's
water reads Bergen (5.17 annual, 1.46 winter) while its land reads Anchorage (4.98, coldest
month -9.0).

Norway is not warm because the Atlantic is warm. It is warm because it is a WEST-FACING coast
standing in the westerly belt, so the air arrives having crossed the warm water. Iceland,
Ireland, Scotland, British Columbia, southern Chile and the South Island of New Zealand are
all the same arrangement. Every one of them faces the prevailing wind.

So the question is not how much more heat the northern seas can be made to carry. It is
whether Cearoi HAS a west-facing mid-latitude coast, and what the model already says about it.
This script asks the map, rather than assuming the answer either way.
"""
import json
import numpy as np
from scipy import ndimage

R_M = 6530.0 * 1.60934 * 1000.0
NROW, NCOL = 2625, 5250
YEAR_DAYS, MONTH_DAYS = 620.0, 30.0
land = np.load("g9_land_v11b.npy"); ocean = ~land
W = np.load("l5_winds_v20.npz"); u = W["u"].astype(np.float64); v = W["v"].astype(np.float64)
ST = np.load("coast_climate_v20.npz")["T_phases"].astype(np.float32)
SST = np.load("sst_overturning_v20.npz")["sst"].astype(np.float64)
LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)

sm = ndimage.uniform_filter(land.astype(np.float32), size=25)
gy, gx = np.gradient(sm)
ox, oy = -gx, gy                       # points from land out to sea (east, north)
n = np.hypot(ox, oy) + 1e-9; ox, oy = ox / n, oy / n
sp = np.hypot(u, v) + 1e-9
onshore = -(u * ox + v * oy) / sp      # +1: wind arrives off the sea
coast = ndimage.binary_dilation(ocean, np.ones((5, 5))) & land

n_mon = int(round(YEAR_DAYS / MONTH_DAYS))
mon_phase = (np.arange(n_mon) + 0.5) * (ST.shape[0] / n_mon)
def months(mask):
    ser = np.array([ST[p][mask].mean() for p in range(ST.shape[0])])
    return np.interp(mon_phase, np.arange(ST.shape[0] + 1), np.r_[ser, ser[0]])

print("=" * 78)
print("WHERE THE WIND COMES OFF THE SEA  (coastal land, |lat| 40-65)")
print("=" * 78)
band = coast & (np.abs(LAT[:, None]) >= 40) & (np.abs(LAT[:, None]) <= 65)
print("   coastal cells in the band: %d" % band.sum())
for lo, hi, nm in ((0.6, 1.01, "strongly onshore (Bergen-like exposure)"),
                   (0.3, 0.6, "partly onshore"), (-0.3, 0.3, "along-shore"),
                   (-1.01, -0.3, "offshore (Halifax-like)")):
    m = band & (onshore >= lo) & (onshore < hi)
    print("   %-40s %7d cells  %5.1f%%" % (nm, m.sum(), 100 * m.sum() / band.sum()))

print("\n" + "=" * 78)
print("THE STRONGLY-ONSHORE COASTS, LARGEST FIRST")
print("=" * 78)
cand = band & (onshore >= 0.6)
lab, nlab = ndimage.label(ndimage.binary_dilation(cand, np.ones((9, 9))))
sizes = ndimage.sum(cand, lab, range(1, nlab + 1))
order = np.argsort(sizes)[::-1]
print("%-6s %8s %9s %9s %9s %8s %8s %7s %s"
      % ("#", "cells", "lat", "lon", "annual", "coldest", "warmest", "mo>=10", "reads as"))
out = []
for rank, li in enumerate(order[:10], 1):
    m = cand & (lab == li + 1)
    if m.sum() < 400:
        continue
    rr, cc = np.where(m)
    mon = months(m)
    cold, warm = float(mon.min()), float(mon.max())
    cls = ("E tundra" if warm < 10 else
           ("C oceanic" if cold >= -3 and warm < 22 else
            ("C warm-summer" if cold >= -3 else "D continental")))
    la = float(LAT[rr].mean()); lo = float(LON[cc].mean())
    sst_near = float(np.nanmean(np.where(ndimage.binary_dilation(m, np.ones((15, 15))) & ocean, SST, np.nan)))
    out.append(dict(rank=rank, cells=int(m.sum()), lat=round(la, 1), lon=round(lo, 1),
                    annual=round(float(mon.mean()), 2), coldest=round(cold, 2),
                    warmest=round(warm, 2), months_ge10=int((mon >= 10).sum()),
                    offshore_SST=round(sst_near, 2), koppen_T=cls))
    print("%-6d %8d %8.1fN %8.1fE %9.2f %8.2f %8.2f %7d %s"
          % (rank, m.sum(), la, lo, mon.mean(), cold, warm, (mon >= 10).sum(), cls))
print("\n   Bergen for comparison: annual 7.9, coldest 1.5, warmest 15.0, 5 months >= 10 C.")
json.dump(dict(band_cells=int(band.sum()),
               share_strongly_onshore=round(float((band & (onshore >= 0.6)).sum()) / band.sum(), 4),
               candidates=out), open("find_oceanic_coasts_v20.json", "w"), indent=2)
print("\nwrote find_oceanic_coasts_v20.json")
