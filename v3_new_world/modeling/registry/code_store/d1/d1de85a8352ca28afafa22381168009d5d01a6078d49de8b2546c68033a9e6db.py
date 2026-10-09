"""Fit Polnaria's polar projection to the world map's own polar coastline.

The inherited convention (`intermediates/polnaria_polar.json`: rim = 25 deg colatitude at the
disc edge, centre = bbox centre) reprojects to only ~63% land IoU against the world map, where
the ten equirectangular sheets reach 91-97%. Reading the drawn graticule did not settle it
either: the three dashed parallels sit at radii 1387.5 / 2134.5 / 2882.5 px, equally spaced by
747.5 px -- confirming an equidistant projection -- but 107.5 px short of where labels of
80/75/70 S would put them under the inherited rim, which no valid equidistant mapping explains
(r must vanish at the pole). Either the centre estimate or the rim is wrong.

So the projection is fitted the way the ten sheets were: solve for the parameters that put the
drawn coastline where the world map says the coastline is. Free parameters are the disc centre
(cx, cy) and the radial scale in pixels per degree of colatitude. The mapping stays azimuthal
equidistant; nothing about the drawing is deformed.

Diagnostic only -- reports the fit and its improvement, adopts nothing.
"""
import argparse, json
from pathlib import Path
import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
WORLD = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
GRID_LAT = 84.375


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--masks", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--max-colat", type=float, default=26.0,
                    help="northern limit of the fit zone, degrees of colatitude")
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)

    world = np.load(WORLD, allow_pickle=False)
    NY, NX = world.shape
    z = np.load(a.masks, allow_pickle=False)
    pland = z["land"]
    ex = json.loads(str(z["_meta"]))
    cx0, cy0 = ex["disc_center_xy"]
    R0, RIM0 = ex["disc_radius_px"], ex["rim_colat_deg"]

    lat = GRID_LAT - (np.arange(NY) + 0.5) * (2 * GRID_LAT / NY)
    rows = np.flatnonzero(lat <= -(90.0 - a.max_colat))
    lon = (np.arange(NX) + 0.5) * (360.0 / NX)
    LA, LO = np.meshgrid(lat[rows], lon, indexing="ij")
    colat = 90.0 + LA
    sin_t, cos_t = np.sin(np.deg2rad(LO)), np.cos(np.deg2rad(LO))
    wsub = world[rows]
    H, W = pland.shape

    def iou(cx, cy, ppd, rot=0.0, flip=False):
        # A polar view has a free rotation (where the sheet puts 0 deg) and a handedness
        # (whether longitude runs clockwise or anticlockwise as drawn). Both must be fitted;
        # neither is recorded anywhere, and getting handedness wrong mirrors the continent.
        t = np.deg2rad((-LO if flip else LO) + rot)
        r = colat * ppd
        py = np.rint(cy + r * np.sin(t)).astype(np.int64)
        px = np.rint(cx + r * np.cos(t)).astype(np.int64)
        ok = (py >= 0) & (py < H) & (px >= 0) & (px < W)
        pl = np.zeros_like(wsub)
        pl[ok] = pland[py[ok], px[ok]]
        inter = np.count_nonzero(pl & wsub)
        union = np.count_nonzero(pl | wsub)
        return inter / max(union, 1), pl

    base_ppd = R0 / RIM0
    best = None
    # stage 1: handedness and rotation, at the inherited centre and a scale near the drawn
    # parallel spacing, coarse in rotation
    for flip in (False, True):
        for rot in range(0, 360, 5):
            for ppd in (base_ppd, 149.4):
                sc, _ = iou(cx0, cy0, ppd, rot, flip)
                if best is None or sc > best[0]:
                    best = (sc, cx0, cy0, float(ppd), float(rot), flip)
    # stage 2: centre and scale at the chosen handedness/rotation
    _, bx, by, bp, brot, bflip = best
    for ppd in np.arange(140.0, 172.0, 1.0):
        for dcx in range(-80, 81, 16):
            for dcy in range(-80, 81, 16):
                sc, _ = iou(bx + dcx, by + dcy, ppd, brot, bflip)
                if sc > best[0]:
                    best = (sc, bx + dcx, by + dcy, float(ppd), brot, bflip)
    # stage 3: joint refine
    _, bx, by, bp, brot, bflip = best
    for rot in np.arange(brot - 6, brot + 6.01, 1.0):
        for ppd in np.arange(bp - 3, bp + 3.01, 0.5):
            for dcx in range(-18, 19, 6):
                for dcy in range(-18, 19, 6):
                    sc, _ = iou(bx + dcx, by + dcy, ppd, rot, bflip)
                    if sc > best[0]:
                        best = (sc, bx + dcx, by + dcy, float(ppd), float(rot), bflip)

    s, cx, cy, ppd, rot, flip = best
    base_s, _ = iou(cx0, cy0, base_ppd, 0.0, False)
    _, pl_best = iou(cx, cy, ppd, rot, flip)
    inherited_rim = RIM0
    fitted_rim = R0 / ppd

    out = {"_meta": "c1_polnaria_fit_v1; diagnostic; nothing adopted",
           "inherited": {"center_xy": [cx0, cy0], "px_per_deg_colat": round(base_ppd, 3),
                         "rim_colat_deg": inherited_rim, "land_iou": round(base_s, 4)},
           "fitted": {"center_xy": [float(cx), float(cy)], "px_per_deg_colat": round(ppd, 3),
                      "lon_rotation_deg": round(float(rot), 2), "lon_flipped": bool(flip),
                      "implied_rim_colat_deg": round(fitted_rim, 3),
                      "implied_rim_lat": round(-(90 - fitted_rim), 2),
                      "land_iou": round(s, 4)},
           "improvement_iou": round(s - base_s, 4),
           "fit_zone_max_colat_deg": a.max_colat,
           "counts_at_fit": {
               "both_land": int(np.count_nonzero(pl_best & wsub)),
               "world_only": int(np.count_nonzero(wsub & ~pl_best)),
               "polnaria_only": int(np.count_nonzero(pl_best & ~wsub))},
           "caveat": "A fitted rim differing from the inherited 25 deg means the sheet's plot "
                     "extent was not what polnaria_polar.json recorded. The drawn parallels "
                     "should be re-read against the fitted parameters to confirm."}
    (a.output / "polnaria_fit.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
