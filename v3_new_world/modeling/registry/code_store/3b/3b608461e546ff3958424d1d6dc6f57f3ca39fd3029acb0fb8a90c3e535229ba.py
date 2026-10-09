"""R5-4 authored terrain for the four world-only equatorial islands.

These islands appear on the world map and on no detail sheet, so R5-4 preserves them but they
arrive with no elevation. The author specified their terrain directly on 2026-09-18:

  largest (237 cells)  a large lone mountain of 6,500 m at its centre, surrounded by rough hill
                       land that tapers off to lower-lying fertile broad plains
  three smaller        relatively flat, a few modest hills, mean height 100 m above sea level

This is AUTHORED terrain, not extracted. It is the only elevation in the build that does not
come from a drawn sheet, and every file it writes says so in its `_meta`.

Method. Each island is generated in a local equirectangular frame at `--km-per-px`, then block-
averaged to the world grid. Terrain is a function of normalised distance to its own coast, so it
is resolution-independent and regenerable at the Phase C stitch resolution:

  plains   d < PLAINS_TO   linear 0 -> PLAINS_TOP, low relief          "lower lying fertile plains"
  hills    d < HILLS_TO    PLAINS_TOP -> HILLS_TOP, roughness added    "rough hill land"
  summit                   a cone of PEAK_M over PEAK_RADIUS_KM        "large lone mountain"

The summit sits at the island's pole of inaccessibility -- the land point furthest from the
coast -- which is what "its centre" means for an irregular shape, and is stable under
resolution change in a way a bounding-box centre is not.

Roughness is a fixed-seed band-limited noise field, so runs are reproducible.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "ChatGPT/physical_model/scripts"))
import c1_registration_review_v1 as geom
from connected_components_v2 import components
geom.components = components

NEW = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918"
GEN = PROJECT / "ChatGPT/physical_model/outputs/hill_art_v3_20260918_01"
WORLD = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
S8 = np.ones((3, 3), bool)
CEILING_M = 8424.0  # author-locked relief ceiling, CEAROI_V3_CONSTANTS.md

# --- constants; see derivations/16_authored_islands.md for basis and sensitivity -------------
PEAK_M = 6500.0          # author-specified
PEAK_RADIUS_KM = 90.0    # 7.2% mean slope: a large massif, between Kilimanjaro and Mauna Loa
PLAINS_TO = 0.45         # fraction of max distance-to-coast held as plains
HILLS_TO = 0.88          # outer edge of the rough hill belt
PLAINS_TOP_M = 120.0
HILLS_TOP_M = 700.0
HILL_ROUGH_M = 260.0     # 1-sigma roughness inside the hill belt
PLAIN_ROUGH_M = 22.0     # 1-sigma roughness on the plains; keeps them broad and low
SMALL_MEAN_M = 100.0     # author-specified mean for the three smaller islands
SMALL_HILL_M = 250.0     # crest of the modest hills on those islands
SMALL_ROUGH_KM = 55.0    # hill spacing. Must be well under each island's span or the noise
                         # averages to a single dome and the islands render dead flat; at 55 km
                         # the smallest (~150 km across) carries 2-3 hills, the 73-cell one ~6.
SEED = 20260918


def noise(shape, rng, scale_px):
    """Band-limited noise, unit variance, correlation length ~scale_px."""
    a = rng.standard_normal(shape)
    a = ndimage.gaussian_filter(a, max(1.0, scale_px), mode="nearest")
    return a / (a.std() or 1.0)


def build(mask, km_per_px, rng, big):
    """Elevation in metres for one island, given its boolean mask in a local frame."""
    dist = ndimage.distance_transform_edt(mask)
    dmax = float(dist.max())
    if dmax <= 0:
        return np.zeros(mask.shape)
    d = dist / dmax
    h = np.zeros(mask.shape)

    if big:
        plains = d < PLAINS_TO
        h[plains] = PLAINS_TOP_M * (d[plains] / PLAINS_TO)
        belt = (d >= PLAINS_TO) & (d < HILLS_TO)
        t = (d[belt] - PLAINS_TO) / (HILLS_TO - PLAINS_TO)
        h[belt] = PLAINS_TOP_M + (HILLS_TOP_M - PLAINS_TOP_M) * t
        core = d >= HILLS_TO
        h[core] = HILLS_TOP_M

        rough = noise(mask.shape, rng, 55.0 / km_per_px)
        amp = np.where(d < PLAINS_TO, PLAIN_ROUGH_M,
                       HILL_ROUGH_M * np.clip((d - PLAINS_TO) / 0.2, 0, 1))
        h += rough * amp

        # One cone at the pole of inaccessibility, rising out of the rough hill core rather
        # than off a plain. Scaled so the SUMMIT reaches PEAK_M exactly: the author's 6,500 m
        # is an elevation above sea level, not relief added to whatever lies beneath it.
        sy, sx = np.unravel_index(int((dist * mask).argmax()), mask.shape)
        yy, xx = np.indices(mask.shape)
        r_km = np.hypot(yy - sy, xx - sx) * km_per_px
        cone = np.clip(1.0 - r_km / PEAK_RADIUS_KM, 0, 1) ** 1.6
        h += (PEAK_M - h[sy, sx]) * cone
    else:
        hills = noise(mask.shape, rng, SMALL_ROUGH_KM / km_per_px)
        h = SMALL_MEAN_M + SMALL_HILL_M * 0.5 * hills
        h = np.maximum(h, 8.0)

    # Coast falls to sea level; nothing authored may exceed the locked ceiling.
    edge = np.clip(dist * km_per_px / 45.0, 0, 1)
    h *= edge
    h = np.clip(h, 0.0, CEILING_M)
    h[~mask] = 0.0

    if not big:  # restore the author's stated mean after the coastal taper pulled it down
        m = h[mask].mean()
        if m > 0:
            h[mask] = np.clip(h[mask] * (SMALL_MEAN_M / m), 0.0, CEILING_M)
    return h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--km-per-px", type=float, default=4.0)
    ap.add_argument("--output", type=Path, default=NEW / "authored_islands")
    a = ap.parse_args()

    world = np.load(WORLD, allow_pickle=False)
    union = np.zeros(world.shape, bool)
    for d in sorted(p for p in NEW.iterdir() if p.is_dir()):
        t = json.loads((d / "candidate_transform.json").read_text(encoding="utf-8"))
        tr = geom.Transform(tuple(t["source_shape"]), tuple(t["reduced_shape"]), t["reflect"],
                            t["rotation_deg"], tuple(t["crop_yxyx"]), tuple(t["scaled_shape"]),
                            tuple(t["offset_yx"]), tuple(t["world_shape"]), t["nominal_scale"])
        with np.load(GEN / d.name / f"intermediates/rf1/{d.name}_rf1_masks.npz", allow_pickle=False) as z:
            union |= tr.apply(z["land"])

    cut = int(112 / 120 * world.shape[0])
    near = ndimage.binary_dilation(union, S8, iterations=3)
    lab, n = ndimage.label(world & ~union, structure=S8)
    standalone = [i for i in range(1, n + 1)
                  if not ((lab == i) & near).any() and np.where(lab == i)[0].min() < cut]
    if not standalone:
        raise SystemExit("No standalone world-only components found")
    sizes = {i: int((lab == i).sum()) for i in standalone}
    biggest = max(sizes, key=sizes.get)

    a.output.mkdir(parents=True, exist_ok=True)
    lat_deg = 2 * 84.375 / world.shape[0]
    lon_deg = 360 / world.shape[1]
    elev_world = np.zeros(world.shape, np.float32)
    rng = np.random.default_rng(SEED)
    rows = []

    for i in sorted(standalone, key=lambda k: -sizes[k]):
        comp = lab == i
        ys, xs = np.where(comp)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        pad = 2
        y0, x0 = max(0, y0 - pad), max(0, x0 - pad)
        y1, x1 = min(world.shape[0], y1 + pad), min(world.shape[1], x1 + pad)
        sub = comp[y0:y1, x0:x1]

        lat_c = 84.375 - (ys.mean() + .5) * lat_deg
        km_lat = lat_deg * 183.42
        km_lon = lon_deg * 183.42 * np.cos(np.deg2rad(lat_c))
        fy = max(1, int(round(km_lat / a.km_per_px)))
        fx = max(1, int(round(km_lon / a.km_per_px)))
        native = np.repeat(np.repeat(sub, fy, 0), fx, 1)

        h = build(native, a.km_per_px, rng, big=(i == biggest))
        # Block-average the native field back onto the world grid.
        hh = h.reshape(sub.shape[0], fy, sub.shape[1], fx).mean((1, 3))
        elev_world[y0:y1, x0:x1] = np.where(sub, hh, elev_world[y0:y1, x0:x1])

        land_h = h[native]
        rows.append({"component": int(i), "cells": sizes[i], "role": "large" if i == biggest else "small",
                     "lat": round(float(lat_c), 2), "lon": round(float(xs.mean() * lon_deg), 2),
                     "native_px": list(native.shape), "km_per_px": a.km_per_px,
                     "mean_m": round(float(land_h.mean()), 1), "max_m": round(float(land_h.max()), 1),
                     "p95_m": round(float(np.percentile(land_h, 95)), 1)})
        np.save(a.output / f"island_{i}_native_elev.npy", h.astype(np.float32))
        np.save(a.output / f"island_{i}_native_mask.npy", native)

    meta = {"_meta": "c1_authored_islands_v1; AUTHORED terrain, not extracted from any sheet; "
                     "author specification 2026-09-18; proposal pending visual review",
            "authority": "AUTHOR_RULINGS_2026-09-18_R5.md R5-4",
            "ceiling_m": CEILING_M, "seed": SEED, "km_per_px": a.km_per_px,
            "constants": {"PEAK_M": PEAK_M, "PEAK_RADIUS_KM": PEAK_RADIUS_KM,
                          "PLAINS_TO": PLAINS_TO, "HILLS_TO": HILLS_TO,
                          "PLAINS_TOP_M": PLAINS_TOP_M, "HILLS_TOP_M": HILLS_TOP_M,
                          "HILL_ROUGH_M": HILL_ROUGH_M, "SMALL_MEAN_M": SMALL_MEAN_M},
            "islands": rows}
    np.save(a.output / "islands_world_elev.npy", elev_world)
    (a.output / "islands.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    print(f"{'component':>10}{'cells':>7}{'role':>7}{'lat':>8}{'lon':>8}{'mean m':>9}{'p95 m':>8}{'max m':>9}")
    for r in rows:
        print(f"{r['component']:>10}{r['cells']:>7}{r['role']:>7}{r['lat']:>8.1f}{r['lon']:>8.1f}"
              f"{r['mean_m']:>9.1f}{r['p95_m']:>8.1f}{r['max_m']:>9.1f}")
    print(f"\nwrote {a.output}")


if __name__ == "__main__":
    main()
