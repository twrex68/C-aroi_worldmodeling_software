#!/usr/bin/env python3
# REUSE CHECK: Existing H7 physical viewer v2 supplies source, Earth, and
# geomorphic panels; v3 reads the stage step count for accurate labels.
"""Make a scale-correct saved-file H7 diagnostic beside an Earth control.

REUSE CHECK: searched the code inventory, generation registry, current H7
reports and scripts for relief viewers. The older h7_saved_relief_view_20261024
is the closest asset, but hardcodes a clipped window and square-pixel display;
this is its general, parameterized successor. The installed Stage D thumbnail
cannot show the measured patches. H7 v4 remains the measurement authority.
This scratch viewer does not produce terrain or an H7 acceptance label.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
import numpy as np
from scipy.interpolate import RegularGridInterpolator


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--stage", type=Path, required=True)
    ap.add_argument("--field", type=Path, required=True)
    ap.add_argument("--h7", type=Path, required=True)
    ap.add_argument("--reference", type=Path, required=True)
    ap.add_argument("--reference-lat", type=float, required=True)
    ap.add_argument("--reference-lon", type=float, required=True)
    ap.add_argument("--window", type=int, nargs=4, metavar=("Y", "X", "H", "W"), required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.out.exists():
        raise SystemExit(f"REFUSED: output exists: {a.out}")
    scripts = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(scripts))
    import cearoi_metric_v1 as metric
    import cearoi_sheet_geom_v2 as sheet

    report = json.loads(a.h7.read_text(encoding="utf-8"))
    if report.get("h7_acceptance_status") != "not_assessed" or len(report["lones"]) != 1:
        raise SystemExit("REFUSED: expected one unresolved H7 diagnostic")
    lone = report["lones"][0]
    if lone["footprint_support"]["status"] != "contained_in_saved_window":
        raise SystemExit("REFUSED: lone footprint clipped")
    if lone["exterior_profile"]["status"] != "measured":
        raise SystemExit("REFUSED: exterior collar incomplete")
    wy, wx, wh, ww = map(int, report["window"])
    y0, x0, h, w = a.window
    if min(h, w) <= 0 or not (wy <= y0 and wx <= x0 and y0+h <= wy+wh and x0+w <= wx+ww):
        raise SystemExit("REFUSED: plate crop outside verified window")
    sy, sx = lone["global_summit_yx"]
    if not (y0 <= sy < y0+h and x0 <= sx < x0+w):
        raise SystemExit("REFUSED: summit outside plate")
    local = np.s_[y0-wy:y0-wy+h, x0-wx:x0-wx+w]
    heights = [np.asarray(np.load(a.stage/name, mmap_mode="r")[local], np.float64)
               for name in ("lp_lem_start.npy", "lp_lem_raw.npy", "lp_lem.npy")]
    with np.load(a.field) as field:
        cls = np.asarray(field["source_cls"][y0:y0+h, x0:x0+w], np.uint8)
    if not all(z.shape == (h, w) and np.isfinite(z).all() for z in heights):
        raise SystemExit("REFUSED: invalid saved height crop")

    geom = sheet.sheet_geom(a.slug)
    lat0, lon0 = (float(q) for q in geom.latlon(sy, sx))
    yy, xx = np.meshgrid(np.arange(y0-.5, y0+h+.5),
                         np.arange(x0-.5, x0+w+.5), indexing="ij")
    lat, lon = geom.latlon(yy, xx)
    east = (np.asarray(lon)-lon0)*metric.KM_PER_DEG*math.cos(math.radians(lat0))
    north = (np.asarray(lat)-lat0)*metric.KM_PER_DEG
    ec = .25*(east[:-1,:-1]+east[1:,:-1]+east[:-1,1:]+east[1:,1:])
    nc = .25*(north[:-1,:-1]+north[1:,:-1]+north[:-1,1:]+north[1:,1:])
    with np.load(a.reference) as ref:
        rz = np.asarray(ref["z"], np.float64)
        rlat = np.asarray(ref["lat"], np.float64)
        rlon = np.asarray(ref["lon"], np.float64)
    sample_lat = a.reference_lat + nc/111.195
    sample_lon = a.reference_lon + ec/(111.195*math.cos(math.radians(a.reference_lat)))
    earth = RegularGridInterpolator((rlat[::-1], rlon), rz[::-1,:],
                                    bounds_error=True)(np.stack((sample_lat, sample_lon), axis=-1))

    stage_report = json.loads((a.stage / 'report.json').read_text(encoding='utf-8'))
    tile_ledger = stage_report['tile_ledger']
    if len(tile_ledger) != 1 or tile_ledger[0].get('steps') is None:
        raise SystemExit('REFUSED: viewer requires one completed tile with a saved step count')
    step_count = int(tile_ledger[0]['steps'])
    fig, axes = plt.subplots(2, 2, figsize=(15, 16))
    panels = [("LP saved start", heights[0]), (f"LP raw after {step_count} steps", heights[1]),
              (f"LP fitted after {step_count} steps", heights[2]),
              ("Earth control: Askja, ETOPO 2022", earth)]
    for i, (ax, (title, z)) in enumerate(zip(axes.flat, panels)):
        norm = Normalize(vmin=0 if i == 3 else 500, vmax=2200 if i == 3 else 5000)
        im = ax.pcolormesh(east, north, z, cmap="terrain", norm=norm, shading="flat")
        ax.contour(ec, nc, z, levels=np.arange(0, 5500, 500),
                   colors="#303030", linewidths=.35, alpha=.55)
        if i < 3:
            ax.contour(ec, nc, cls == 5, levels=[.5], colors=["#b11f42"], linewidths=1.4)
            marks = [("S", (sy, sx), "black"),
                     ("F", lone["closed_depressions"]["footprint"]["deepest_global_yx"], "#e11d48"),
                     ("R", lone["closed_depressions"]["two_cell_ring"]["deepest_global_yx"], "#7528af")]
            for label, (my, mx), color in marks:
                if y0 <= my < y0+h and x0 <= mx < x0+w:
                    ax.scatter(ec[my-y0,mx-x0], nc[my-y0,mx-x0], s=55,
                               facecolors="white", edgecolors=color, linewidths=1.4, zorder=5)
                    ax.annotate(label, (ec[my-y0,mx-x0], nc[my-y0,mx-x0]),
                                xytext=(4,4), textcoords="offset points", color=color, fontsize=9)
        else:
            ax.scatter(0, 0, s=55, facecolors="white", edgecolors="black", linewidths=1.4)
            ax.annotate("Askja", (0,0), xytext=(4,4), textcoords="offset points", fontsize=9)
        ax.set_aspect("equal", adjustable="box")
        ax.set_title(f"{title}  |  {z.min():.0f}–{z.max():.0f} m", fontsize=12)
        ax.set_xlabel("east of lone / Askja centre (km)")
        ax.set_ylabel("north of lone / Askja centre (km)")
        ax.plot([-70,-20], [-178,-178], color="black", lw=3)
        ax.text(-45, -174, "50 km", ha="center", fontsize=9)
        fig.colorbar(im, ax=ax, fraction=.035, pad=.02, label="elevation (m)")
    fig.suptitle(f"H7 diagnostic: closed lows after {step_count} model steps\n"
                 "Same physical sampling; contour interval 500 m; colour stretches differ by planet", fontsize=15)
    nwlat, nwlon = (float(q) for q in geom.latlon(y0, x0))
    selat, selon = (float(q) for q in geom.latlon(y0+h-1, x0+w-1))
    fig.text(.5,.065, f"LP global y{y0}–{y0+h-1}, x{x0}–{x0+w-1}; "
             f"NW {nwlat:.2f}°N {nwlon:.2f}°E; SE {selat:.2f}°N {selon:.2f}°E; "
             f"summit {lat0:.2f}°N {lon0:.2f}°E", ha="center", fontsize=9)
    fig.text(.5,.045, "Red outline = source class-5 lone; S = summit, F = footprint low, R = two-cell-ring low. "
             "Earth: NOAA ETOPO 2022 resampled to LP spacing.", ha="center", fontsize=9)
    fig.text(.5,.025, "Diagnostic only: H7 form unresolved; this window is not terrain acceptance.",
             ha="center", fontsize=9)
    fig.subplots_adjust(left=.08, right=.95, bottom=.14, top=.91, hspace=.24, wspace=.28)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out, dpi=170, facecolor="white")
    print(a.out)


if __name__ == "__main__":
    main()
