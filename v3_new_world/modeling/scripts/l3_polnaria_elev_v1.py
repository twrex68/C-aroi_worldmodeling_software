"""Polnaria native elevation (polar frame), then the 20% ice-cap reduction, then the world grid.

Author rulings, 2026-09-18 (R6):
  * Polnaria gets REAL mountains under the R3 extraction rules, then a 20% reduction applied to
    Polnaria ONLY, for ice-cap erosion. The ice cap itself must EMERGE from later layers; it is
    not baked into this terrain.
  * The world map does not capture the poles. Polnaria's detail map must be preserved in the
    data generated for future runs -- including the 35% of it that lies beyond 84.375 S and has
    nowhere to go on the world grid.
  * Overlay: where Polnaria's map has water and the world map has land, THE WORLD MAP WINS.
    Collisions are to be reported.
  * North pole: any unpictured terrain is ocean, for now.

Height relations are derivation 11's, reused so Polnaria is not a fresh invention:
  plains  h = 90 + 240 (1 - exp(-D2coast / 450 km))
  crest   h = plain + (CEIL - plain) * dens^0.9 * min(1.25 * shape^0.55, 1)
  lone    h = plain + (1680 + 2960 sqrt(area/A_ref) - plain) * (d_edge/d_max)^0.8
  hills   h = plain + (1680 - plain) * hilldens          (derivation 11's foothill band)
  ceiling h = min(h, 8424)

NOT APPLIED, and this must not be misread as a finished sheet: the fluvial stream-power pass,
ridged dissection, hillslope diffusion, droplet texture, cliffs, apron grassfire and pass
saddles. Those live in l3_continent_rf1 / l3_fluvial_rf1, which need mask classes Polnaria has
no equivalent for and an OpenCV that is not installed on this host. Polnaria's field is
therefore SMOOTHER than the ten sheets at the same stage, and its relief statistics are not
directly comparable to their post-erosion numbers.
"""
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
WORLD = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
CEIL_M = 8424.0
KM_PER_DEG = 183.42
ICE_FACTOR = 0.80           # author: reduce 20%, Polnaria only, for ice-cap erosion
PLAIN_SHORE_M, PLAIN_RISE_M, PLAIN_SCALE_KM = 90.0, 240.0, 450.0
LONE_BASE_M, LONE_SPAN_M = 1680.0, 2960.0
HILL_TOP_M = 1680.0
GRID_LAT = 84.375


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--masks", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)

    z = np.load(a.masks, allow_pickle=False)
    land, mountain, hill = z["land"], z["mountain"], z["hill"]
    ex = json.loads(str(z["_meta"]))
    cx, cy = ex["disc_center_xy"]
    R, RIM = ex["disc_radius_px"], ex["rim_colat_deg"]
    km_px = RIM * KM_PER_DEG / R

    # --- plains -----------------------------------------------------------------------------
    d_coast = ndimage.distance_transform_edt(land) * km_px
    plain = PLAIN_SHORE_M + PLAIN_RISE_M * (1.0 - np.exp(-d_coast / PLAIN_SCALE_KM))
    h = np.where(land, plain, 0.0).astype(np.float32)

    # --- split mountain groups into ranges and lone peaks by drawn size ----------------------
    mlab, mn = ndimage.label(mountain, structure=np.ones((3, 3), bool))
    marea = np.bincount(mlab.ravel(), minlength=mn + 1)
    marea[0] = 0
    # The break is the sheet's own: the median group area. R-B1-1 scales lone peaks by drawn
    # size, so the split only decides which relation applies, not a discontinuity in height.
    areas = marea[marea > 0]
    a_ref = float(np.median(areas)) if len(areas) else 1.0
    is_range = marea >= a_ref
    is_range[0] = False
    ranges = is_range[mlab]
    lone = mountain & ~ranges

    # --- crest ------------------------------------------------------------------------------
    sigma = max(1.0, 32.0 * (2.146 / km_px))   # derivation 11 uses 32 px at 2.146 km/px
    dens = ndimage.gaussian_filter(ranges.astype(np.float32), sigma)
    p90 = np.percentile(dens[ranges], 90) if ranges.any() else 1.0
    dens = np.clip(dens / max(p90, 1e-6), 0, 1)
    shape = np.zeros_like(h)
    if ranges.any():
        de = ndimage.distance_transform_edt(ranges)
        rl, rn = ndimage.label(ranges, structure=np.ones((3, 3), bool))
        mx = ndimage.maximum(de, rl, index=np.arange(1, rn + 1))
        mxf = np.concatenate([[1.0], np.maximum(mx, 1e-6)])
        shape = np.where(ranges, de / mxf[rl], 0.0)
    crest = plain + (CEIL_M - plain) * dens ** 0.9 * np.minimum(1.25 * shape ** 0.55, 1.0)
    h = np.where(ranges, np.maximum(h, crest), h)

    # --- lone peaks -------------------------------------------------------------------------
    if lone.any():
        ll, ln = ndimage.label(lone, structure=np.ones((3, 3), bool))
        la = np.bincount(ll.ravel(), minlength=ln + 1).astype(np.float64); la[0] = 0
        de = ndimage.distance_transform_edt(lone)
        mx = ndimage.maximum(de, ll, index=np.arange(1, ln + 1)) if ln else np.array([])
        mxf = np.concatenate([[1.0], np.maximum(mx, 1e-6)])
        peak = LONE_BASE_M + LONE_SPAN_M * np.sqrt(np.clip(la / max(a_ref, 1.0), 0, 4))
        hl = plain + (peak[ll] - plain) * (de / mxf[ll]) ** 0.8
        h = np.where(lone, np.maximum(h, hl), h)

    # --- hills / rough country --------------------------------------------------------------
    if hill.any():
        hs = max(1.0, 19.0 * (2.146 / km_px))
        hd = ndimage.gaussian_filter(hill.astype(np.float32), hs)
        hp90 = np.percentile(hd[hill], 90)
        hd = np.clip(hd / max(hp90, 1e-6), 0, 1)
        hh = plain + (HILL_TOP_M - plain) * hd
        h = np.where(hill & ~mountain, np.maximum(h, hh), h)

    h = np.clip(h, 0.0, CEIL_M)
    h[~land] = 0.0
    pre = h.copy()
    h *= ICE_FACTOR                      # author ruling: Polnaria only
    h[~land] = 0.0

    # --- latitude / longitude of every native pixel -----------------------------------------
    yy, xx = np.indices(land.shape)
    colat = np.hypot(yy - cy, xx - cx) / R * RIM
    lat = -(90.0 - colat)
    lon = (np.degrees(np.arctan2(yy - cy, xx - cx))) % 360.0
    del yy, xx

    cap = land & (lat < -GRID_LAT)
    stats = {
        "km_per_px": round(km_px, 4), "a_ref_px": a_ref,
        "range_groups": int(is_range.sum()), "lone_groups": int(mn - is_range.sum()),
        "pre_reduction": {"mean_m": round(float(pre[land].mean()), 1),
                          "max_m": round(float(pre.max()), 1),
                          "p99_9_m": round(float(np.percentile(pre[land], 99.9)), 1)},
        "post_reduction": {"mean_m": round(float(h[land].mean()), 1),
                           "max_m": round(float(h.max()), 1),
                           "p99_9_m": round(float(np.percentile(h[land], 99.9)), 1)},
        "bands_pct": {"<500": round(100 * float((h[land] < 500).mean()), 2),
                      "500-1500": round(100 * float(((h[land] >= 500) & (h[land] < 1500)).mean()), 2),
                      "1500-3000": round(100 * float(((h[land] >= 1500) & (h[land] < 3000)).mean()), 2),
                      ">3000": round(100 * float((h[land] >= 3000).mean()), 2)},
        "off_grid_cap": {"land_px": int(cap.sum()),
                         "pct_of_polnaria": round(100 * float(cap.sum()) / float(land.sum()), 1),
                         "mean_m": round(float(h[cap].mean()), 1) if cap.any() else 0.0,
                         "max_m": round(float(h[cap].max()), 1) if cap.any() else 0.0},
        "lat_span": [round(float(lat[land].min()), 1), round(float(lat[land].max()), 1)],
    }
    meta = {"producer": Path(__file__).name,
            "author_ruling": "R6: real mountains under R3, then x0.80 for ice-cap erosion, "
                             "Polnaria only. Ice cap must emerge from later layers, not from this field.",
            "relations": "derivation 11 core: plains/crest/lone/hills/ceiling",
            "not_applied": ["fluvial stream-power", "ridged dissection", "hillslope diffusion",
                            "droplet texture", "cliffs", "apron grassfire", "pass saddles"],
            "ice_factor": ICE_FACTOR, "ceiling_m": CEIL_M,
            "source_extraction": str(a.masks), "stats": stats,
            "status": "proposal; visual review required"}

    np.save(a.output / "polnaria_elev_native.npy", h.astype(np.float32))
    np.save(a.output / "polnaria_elev_native_prereduction.npy", pre.astype(np.float32))
    np.savez_compressed(a.output / "polnaria_native_geo.npz", lat=lat.astype(np.float32),
                        lon=lon.astype(np.float32), land=land, cap=cap,
                        _meta=np.array(json.dumps(meta)))
    (a.output / "elev_report.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(stats, indent=2))
    print(f"wrote {a.output}")


if __name__ == "__main__":
    main()
