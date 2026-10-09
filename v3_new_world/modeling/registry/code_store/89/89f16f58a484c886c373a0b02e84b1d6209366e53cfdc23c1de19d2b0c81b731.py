"""Agent K: island-scale Earth analogue numbers from the in-repo ETOPO 2022 30" windows
(rf1/etopo2022_windows_20260924_v1; NOAA NCEI 2022, doi:10.25921/fd45-gt74). Read-only.

Per window (the main island = the largest z > 0 component):
  area_km2 (cos-lat cell areas), max / mean / p50 / p90 land elevation, hypsometry shares (> 100/200/500/1000/2000 m),
  mean slope (deg, central differences in metres), the coastal cliff share (coast cells = land 4-adjacent to sea;
  "cliff" = the coast cell or its inland 4-neighbours reach >= 100 m [and >= 300 m] -- i.e. a >= 100 m rise within one
  30" cell, ~0.9 km, of the shoreline), the planeze share (land >= 200 m within 50 m of the 5-km envelope -- the
  surviving original surface), the incision depth (envelope - z; p50/p90/p99/max over land >= 200 m) where the envelope
  = a 5-km-radius maximum filter smoothed by a 2.5-km Gaussian (a hull, as the Stage A hull-deficit instrument),
  and the plateau share (slope < 2 deg and z >= 300 m).
For the Big Island: the radial mean slope from Mauna Kea and Mauna Loa summits to the coast (per 5-km ring).
"""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
WIN = PROJECT / "v3_new_world/modeling/intermediates/rf1/etopo2022_windows_20260924_v1"
OUT = Path(__file__).resolve().parent
R_E = 6371.0088
KM_DEG = 2 * np.pi * R_E / 360.0


def analyse(name):
    z = np.load(WIN / f"{name}.npz")
    Z = z["z"].astype(np.float64)
    lat, lon = z["lat"], z["lon"]
    if lat[0] < lat[-1]:          # north-up
        Z = Z[::-1]; lat = lat[::-1]
    step = abs(lat[1] - lat[0])
    dy = step * KM_DEG
    LA = np.repeat(lat[:, None], len(lon), 1)
    dx = step * KM_DEG * np.cos(np.radians(LA))
    area = dy * dx
    land = Z > 0
    lab, n = ndimage.label(land)
    sizes = ndimage.sum(land, lab, range(1, n + 1))
    main = lab == (int(np.argmax(sizes)) + 1)
    out = dict(window=name, cell_km=[round(dy, 4), round(float(dx.mean()), 4)])
    out["area_km2"] = round(float(area[main].sum()), 0)
    zl = Z[main]
    out["max_m"] = round(float(zl.max()), 1)
    out["mean_m"] = round(float((zl * area[main]).sum() / area[main].sum()), 1)
    out["p50_m"] = round(float(np.percentile(zl, 50)), 1)
    out["p90_m"] = round(float(np.percentile(zl, 90)), 1)
    out["hypsometry_share_above"] = {str(t): round(float(area[main & (Z > t)].sum() / area[main].sum()), 3)
                                     for t in (100, 200, 500, 1000, 2000, 3000)}
    gy, gx = np.gradient(Z)
    slope = np.degrees(np.arctan(np.hypot(gy / (dy * 1000), gx / (dx * 1000))))
    out["slope_mean_deg"] = round(float(slope[main].mean()), 2)
    out["slope_p90_deg"] = round(float(np.percentile(slope[main], 90)), 2)
    sea = ~land
    st4 = ndimage.generate_binary_structure(2, 1)
    coast = main & ndimage.binary_dilation(sea, st4)
    inland_max = ndimage.maximum_filter(np.where(main, Z, -1e9), footprint=st4)
    for thr in (100, 300):
        cl = coast & (inland_max >= thr)
        out[f"coast_cliff_share_ge{thr}m"] = round(float(cl.sum() / max(coast.sum(), 1)), 3)
    out["coast_cells"] = int(coast.sum())
    # incision = grey closing - z (closing fills valleys narrower than the disc and returns a plane unchanged, so a
    # regional slope is NOT counted as incision); discs of radius 3 km and 6 km
    hi = main & (Z >= 200)
    for rk in (3.0, 6.0):
        r = max(1, int(round(rk / dy)))
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        fp = (yy ** 2 + xx ** 2) <= r * r
        clo = ndimage.grey_closing(np.where(main, Z, 0.0), footprint=fp)
        inc = np.maximum(clo - Z, 0.0)
        tag = f"r{int(rk)}km"
        out[f"incision_{tag}_m_land_ge200"] = {k: round(float(np.percentile(inc[hi], q)), 1)
                                              for k, q in (("p50", 50), ("p90", 90), ("p99", 99))}
        out[f"incision_{tag}_max_m"] = round(float(inc[hi].max()), 1)
        out[f"uncut_surface_share_{tag}_inc_lt30m_land_ge200"] = round(float((hi & (inc < 30)).sum() / max(hi.sum(), 1)), 3)
    out["plateau_share_slope_lt2_z_ge300"] = round(float((main & (slope < 2) & (Z >= 300)).sum() / main.sum()), 3)
    out["equiv_radius_km"] = round(float(np.sqrt(out["area_km2"] / np.pi)), 1)
    return out, Z, lat, lon, main, dy, dx


res = {"source": "rf1/etopo2022_windows_20260924_v1 (ETOPO 2022 30\", doi:10.25921/fd45-gt74)", "windows": {}}
for nm in ("hawaii_big_island", "kauai", "reunion", "iceland", "ethiopian_rift"):
    o, Z, lat, lon, main, dy, dx = analyse(nm)
    if nm == "hawaii_big_island":
        prof = {}
        for vname, (vla, vlo) in {"Mauna Kea": (19.8207, -155.4681), "Mauna Loa": (19.4756, -155.6054)}.items():
            iy = int(np.argmin(np.abs(lat - vla))); ix = int(np.argmin(np.abs(lon - vlo)))
            w = 4
            sub = Z[iy - w:iy + w + 1, ix - w:ix + w + 1]
            k = np.unravel_index(np.argmax(sub), sub.shape)
            iy, ix = iy - w + k[0], ix - w + k[1]
            LA = np.repeat(lat[:, None], len(lon), 1); LO = np.repeat(lon[None, :], len(lat), 0)
            d = np.hypot((LA - lat[iy]) * KM_DEG, (LO - lon[ix]) * KM_DEG * np.cos(np.radians(lat[iy])))
            rings = []
            for r0 in range(0, 80, 5):
                m = main & (d >= r0) & (d < r0 + 5)
                if m.sum() < 5:
                    break
                rings.append([r0, round(float(Z[m].mean()), 0)])
            ss = [[rings[i][0], round(float(np.degrees(np.arctan((rings[i][1] - rings[i + 1][1]) / 5000.0))), 2)]
                  for i in range(len(rings) - 1)]
            prof[vname] = dict(summit_m=round(float(Z[iy, ix]), 0), ring_mean_elev=rings, ring_slope_deg=ss)
        o["radial_profiles"] = prof
    res["windows"][nm] = o
    print(nm, json.dumps({k: v for k, v in o.items() if k != "radial_profiles"}))
print(json.dumps(res["windows"]["hawaii_big_island"]["radial_profiles"]))
(OUT / "k07_earth_analogues.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
