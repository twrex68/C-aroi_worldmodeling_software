"""Agent K, Stage H proposal -- step 3: identify the six Farhold world islands on the world art (8192x3848,
equirectangular, 0..360E, +-84.375; R16-4 registration), measure them at the art pixel (~8 km), and compare with the
481x1024 world land raster and the S9 stitch. READ-ONLY; writes only into agent_K/.

Land/ocean: the art's ocean is (83,172,233), the land fill (109,170,86), the coast stroke a pale green (150,187,125).
Land = blue channel < B_THR (stroke counted as land: it is the drawn coast line). The area sensitivity to the threshold
is reported (B < 160 / 180 / 200).

Area: spherical, per art pixel = (dlat km) x (dlon km cos lat), R = 10,512.07 km (cearoi_metric_v1, R53-3).
Centroid: area-weighted mean of the unit vectors (exact on the sphere), back to lat/lon.
Track coordinates: along/cross-track relative to the great circle through Titha's centroid at initial bearing 41.9 deg
(R45-2), exact spherical formulas (cross-track = asin(sin d13 sin(t13 - t12)) R; along = acos(cos d13 / cos dxt) R,
signed by the bearing difference).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_metric_v1 as M  # noqa: E402

OUT = Path(__file__).resolve().parent
ART = PROJECT / "Review/Cearoi reference images/Cëaroi New World Map flat no grid.png"
ANNOT = PROJECT / "Review/Cearoi reference images/Cëaroi New World Map flat oceans and seas.png"
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
R = M.RADIUS_KM
W, H = 8192, 3848
LATMAX = M.WORLD_LAT_MAX
DLAT = 2 * LATMAX / H
DLON = 360.0 / W

# the six bodies: the S9 stitch component centroids (world_stitch_20260921_v1 report; ids per farhold_track v3, R45-3)
BODIES = [
    ("W-ISL-01", "Titha", -5.44, 13.33),
    ("W-ISL-05", "Mon Alar", 2.63, 12.96),
    ("W-ISL-02", "(unnamed)", -9.27, 8.72),
    ("W-ISL-03", "(unnamed; pair with 04, R45-3)", -1.18, 8.65),
    ("W-ISL-04", "(unnamed; pair with 03, R45-3)", -3.03, 8.29),
    ("W-ISL-06", "(unnamed; UNLEDGERED-B)", -3.37, 16.89),
]
TRACK_BRG = 41.9


def px(lat, lon):
    return (LATMAX - lat) / DLAT - 0.5, lon / DLON - 0.5


def pix_latlon(y, x):
    return LATMAX - (y + 0.5) * DLAT, (x + 0.5) * DLON


def gc(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dl = np.radians(lon2 - lon1)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    d = 2 * np.arcsin(np.sqrt(a))
    brg = np.degrees(np.arctan2(np.sin(dl) * np.cos(p2),
                                np.cos(p1) * np.sin(p2) - np.sin(p1) * np.cos(p2) * np.cos(dl))) % 360
    return d, brg


def track_coords(lat0, lon0, lat, lon, brg0=TRACK_BRG):
    d13, b13 = gc(lat0, lon0, lat, lon)
    xt = np.arcsin(np.sin(d13) * np.sin(np.radians(b13 - brg0)))
    at = np.arccos(np.clip(np.cos(d13) / np.cos(xt), -1, 1))
    sign = 1.0 if np.cos(np.radians(b13 - brg0)) >= 0 else -1.0
    return float(d13 * R), float(b13), float(sign * at * R), float(xt * R)


def straight_runs(mask, min_len=12):
    """Straight axis-aligned coast runs: rows/cols where >= min_len consecutive boundary pixels share one row (or
    column) with land on one side and water on the other along that full run -- the signature of a clipped coast."""
    out = []
    # horizontal: land at (y, x) and water at (y+1, x) (south edge) or (y-1, x) (north edge)
    for dy, side in ((1, "south"), (-1, "north")):
        sh = np.zeros_like(mask)
        if dy == 1:
            sh[:-1] = mask[:-1] & ~mask[1:]
        else:
            sh[1:] = mask[1:] & ~mask[:-1]
        for y in range(mask.shape[0]):
            row = sh[y]
            if row.sum() < min_len:
                continue
            lab, n = ndimage.label(row)
            for i in range(1, n + 1):
                xs = np.nonzero(lab == i)[0]
                if len(xs) >= min_len:
                    out.append(dict(edge=side, row=int(y), x0=int(xs[0]), x1=int(xs[-1]), n=int(len(xs))))
    for dx, side in ((1, "east"), (-1, "west")):
        sh = np.zeros_like(mask)
        if dx == 1:
            sh[:, :-1] = mask[:, :-1] & ~mask[:, 1:]
        else:
            sh[:, 1:] = mask[:, 1:] & ~mask[:, :-1]
        for x in range(mask.shape[1]):
            col = sh[:, x]
            if col.sum() < min_len:
                continue
            lab, n = ndimage.label(col)
            for i in range(1, n + 1):
                ys = np.nonzero(lab == i)[0]
                if len(ys) >= min_len:
                    out.append(dict(edge=side, col=int(x), y0=int(ys[0]), y1=int(ys[-1]), n=int(len(ys))))
    return out


def main():
    art = np.asarray(Image.open(ART).convert("RGB")).astype(np.int16)
    # region: lat +8 .. -15, lon 3 .. 22
    y0, x0 = [int(v) for v in px(8.0, 3.0)]
    y1, x1 = [int(v) for v in px(-15.0, 22.0)]
    sub = art[y0:y1, x0:x1]
    res = dict(producer="agent_K/k03_identify.py (scratch, read-only)", art=str(ART.name),
               art_shape=[H, W], art_px_km=dict(ns=DLAT * M.KM_PER_DEG, ew_equator=DLON * M.KM_PER_DEG),
               region_px=dict(y0=y0, y1=y1, x0=x0, x1=x1), radius_km=R, bodies=[])
    yy, xx = np.mgrid[y0:y1, x0:x1]
    LA, LO = pix_latlon(yy, xx)
    pxarea = (DLAT * M.KM_PER_DEG) * (DLON * M.KM_PER_DEG * np.cos(np.radians(LA)))
    masks = {}
    for thr in (160, 180, 200):
        land = sub[..., 2] < thr
        lab, n = ndimage.label(land, np.ones((3, 3), bool))
        masks[thr] = (land, lab)
    land, lab = masks[180]
    # world raster + stitch
    wl = np.load(RF / "c1/_world_land_red8.npy")
    st = np.load(RF / "world_stitch_20260921_v1/world_stitch_v1.npz")
    owner = st["owner"]
    wlat, wlon = M.world_latlon(wl.shape)
    WLA = np.repeat(wlat[:, None], wl.shape[1], 1)
    wlab, _ = ndimage.label(owner == 254, np.ones((3, 3), bool))
    dlatw = 2 * LATMAX / wl.shape[0]
    wcell = M.cell_area_km2(WLA, dlatw, 360.0 / wl.shape[1])

    # Titha's centroid first (for the track)
    rows = []
    comp_of = {}
    for bid, name, lat, lon in BODIES:
        py, px_ = px(lat, lon)
        iy, ix = int(round(py)) - y0, int(round(px_)) - x0
        L = lab[iy, ix]
        if L == 0:  # search the nearest land pixel within 6 px
            win = lab[iy - 6:iy + 7, ix - 6:ix + 7]
            vals, cnt = np.unique(win[win > 0], return_counts=True)
            L = int(vals[np.argmax(cnt)])
        comp_of[bid] = int(L)
    res["component_ids"] = comp_of
    # pair check: is 03 the same component as 04 at 8 km?
    res["W03_W04_same_component_at_art_px"] = bool(comp_of["W-ISL-03"] == comp_of["W-ISL-04"])

    # Titha centroid
    def centroid(m):
        a = pxarea[m]
        la, lo = np.radians(LA[m]), np.radians(LO[m])
        v = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], 1)
        c = (v * a[:, None]).sum(0)
        c /= np.linalg.norm(c)
        return float(np.degrees(np.arcsin(c[2]))), float(np.degrees(np.arctan2(c[1], c[0])) % 360)

    tm = lab == comp_of["W-ISL-01"]
    tlat, tlon = centroid(tm)
    res["titha_centroid_art"] = [tlat, tlon]
    done = set()
    for bid, name, lat, lon in BODIES:
        L = comp_of[bid]
        m = lab == L
        rec = dict(id=bid, name=name, stitch_centroid=[lat, lon], art_component=L)
        if L in done:
            rec["note"] = "SAME art component as an earlier body"
        done.add(L)
        clat, clon = centroid(m)
        ys, xs = np.nonzero(m)
        rec["art_pixels"] = int(m.sum())
        rec["area_km2_art_B180"] = float(pxarea[m].sum())
        for thr in (160, 200):
            l2, lb2 = masks[thr]
            L2 = lb2[iy, ix] if False else None
            # the component at the same seed pixel under the other threshold
            sy, sx = ys[len(ys) // 2], xs[len(xs) // 2]
            L2 = lb2[sy, sx]
            rec[f"area_km2_art_B{thr}"] = float(pxarea[lb2 == L2].sum()) if L2 else None
        rec["centroid_art"] = [round(clat, 3), round(clon, 3)]
        rec["bbox_latlon"] = dict(lat_max=float(LA[m].max()), lat_min=float(LA[m].min()),
                                  lon_min=float(LO[m].min()), lon_max=float(LO[m].max()))
        rec["extent_km"] = dict(ns=float((LA[m].max() - LA[m].min() + DLAT) * M.KM_PER_DEG),
                                ew=float((LO[m].max() - LO[m].min() + DLON) * M.KM_PER_DEG
                                         * np.cos(np.radians(clat))))
        per = m & ~ndimage.binary_erosion(m, np.ones((3, 3), bool))
        rec["coast_px"] = int(per.sum())
        rec["coast_km_approx"] = float(per.sum() * 8.06 * 1.06)   # 8-conn boundary px x ~1.06 (diag mix), estimate
        rec["compactness_4piA_P2"] = float(4 * np.pi * m.sum() / max(per.sum(), 1) ** 2)
        d, b, at, xt = track_coords(tlat, tlon, clat, clon)
        rec["from_titha"] = dict(dist_km=round(d, 1), bearing_deg=round(b, 1), along_track_km=round(at, 1),
                                 cross_track_km=round(xt, 1))
        # straight clipped edges
        sub_m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        runs = straight_runs(sub_m, min_len=10)
        for r_ in runs:
            if "row" in r_:
                gy = r_["row"] + ys.min() + y0
                r_["lat"] = round(float(pix_latlon(gy, 0)[0]), 3)
                r_["length_km"] = round(r_["n"] * DLON * M.KM_PER_DEG * np.cos(np.radians(clat)), 1)
            else:
                gx = r_["col"] + xs.min() + x0
                r_["lon"] = round(float(pix_latlon(0, gx)[1]), 3)
                r_["length_km"] = round(r_["n"] * DLAT * M.KM_PER_DEG, 1)
        rec["straight_edges_ge10px"] = runs
        # world raster component(s) and stitch cells overlapping
        wy = np.clip(((LATMAX - LA[m]) / dlatw).astype(int), 0, wl.shape[0] - 1)
        wx = np.clip((LO[m] / (360.0 / wl.shape[1])).astype(int), 0, wl.shape[1] - 1)
        ids, cnt = np.unique(wlab[wy, wx], return_counts=True)
        ids = [int(i) for i, c in zip(ids, cnt) if i > 0]
        rec["stitch_components"] = ids
        sm = np.isin(wlab, ids)
        rec["stitch_cells"] = int(sm.sum())
        rec["stitch_area_km2_ANYrule"] = float(wcell[sm].sum())
        rows.append(rec)
        np.save(OUT / f"mask_{bid}.npy", m[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
        rec["mask_origin_art_px"] = [int(ys.min() + y0), int(xs.min() + x0)]
    res["bodies"] = rows

    # the author's red dot (R16-4) on the annotated art: red pixels near Titha
    an = np.asarray(Image.open(ANNOT).convert("RGB")).astype(np.int16)
    ty, tx = px(tlat, tlon)
    win = an[int(ty) - 60:int(ty) + 60, int(tx) - 60:int(tx) + 60]
    red = (win[..., 0] > 200) & (win[..., 1] < 90) & (win[..., 2] < 90)
    lab_r, nr = ndimage.label(red)
    if nr:
        sizes = ndimage.sum(red, lab_r, range(1, nr + 1))
        k = int(np.argmax(sizes)) + 1
        ry, rx = ndimage.center_of_mass(lab_r == k)
        gy, gx = ry + int(ty) - 60, rx + int(tx) - 60
        dl, dln = pix_latlon(gy, gx)
        res["author_red_dot"] = dict(px_xy=[round(gx, 1), round(gy, 1)], lat=round(float(dl), 3),
                                     lon=round(float(dln), 3), size_px=int(sizes[k - 1]))
        # position inside Titha: fraction from the north edge to the south edge along its meridian
        bb = rows[0]["bbox_latlon"]
        res["author_red_dot"]["frac_from_north_edge"] = round((bb["lat_max"] - dl) / (bb["lat_max"] - bb["lat_min"]), 3)
    (OUT / "k03_identify.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for r_ in rows:
        print(r_["id"], r_["art_component"], r_["art_pixels"], round(r_["area_km2_art_B180"]),
              r_["area_km2_art_B160"] and round(r_["area_km2_art_B160"]),
              r_["area_km2_art_B200"] and round(r_["area_km2_art_B200"]),
              r_["centroid_art"], r_["extent_km"], r_["from_titha"], "stitch", r_["stitch_cells"],
              round(r_["stitch_area_km2_ANYrule"]), "straight", [(e["edge"], e["n"], e.get("lat", e.get("lon"))) for e in r_["straight_edges_ge10px"]])
    print("same 03/04:", res["W03_W04_same_component_at_art_px"])
    print("red dot", res.get("author_red_dot"))


if __name__ == "__main__":
    main()
