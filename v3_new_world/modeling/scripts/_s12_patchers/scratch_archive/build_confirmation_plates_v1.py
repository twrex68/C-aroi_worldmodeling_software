#!/usr/bin/env python3
r"""build_confirmation_plates_v1.py -- worker_FDX, Cearoi fjord-district extraction task: the R117-2 confirmation
plates, one per sheet.

Uses the copied renderer (cearoi_diag_render_v1_fdx.py, a verbatim copy of
...\scratchpad\worker_A1\cearoi_diag_render_v1.py) for the terrain colour relief + z=1 hillshade, the graticule,
the scale bar and the world locator -- all UNCHANGED drawing logic. The one change the brief asked for: the
world_locator() call below places the inset in the TOP-RIGHT margin, above the main terrain axes and well below
the suptitle, instead of the overlapping placement plates_diagnostic_v1.py used -- a caller-side rect choice
(world_locator() itself takes the rect from its caller; there is nothing else to move).

Each plate: one sheet's own terrain over the bounding box of its extracted district(s) + its existing fjord
region (if any), padded; the extracted district outline(s) in red (each labelled with its id); the existing
region in dashed yellow; graticule; scale bar; world locator; a legend; and a caption with the areas and the
author's question.

Reads only: the reference images (for the separate composite step, not here), rf1 heights/partition/fjord-region
files (read-only), and this workspace's own fjord_districts_v1.npz/json. Writes only into this workspace.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                     # noqa: E402
from matplotlib.lines import Line2D                 # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
SCRIPTS = PROJECT / "v3_new_world" / "modeling" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import cearoi_diag_render_v1_fdx as D                # noqa: E402  (the copied renderer)
import cearoi_s12_sheet_geom_v3 as G3                # noqa: E402

PLATES = HERE / "plates"
PLATES.mkdir(exist_ok=True)

from extract_fjord_districts_v1 import SHEETS        # noqa: E402  (same slug -> heights/partition/region paths)

PAD_FRAC = 0.10          # padding around the union bbox, as a fraction of its own height/width
TARGET_MAXPX = 1900.0    # target long-side pixel count for the display grid
KM_PER_PX_MIN = 1.0
KM_PER_PX_MAX = 14.0


def load_npz_dict(path, keys):
    with np.load(path) as d:
        return {k: d[k] for k in keys}


def union_bbox(native_shape, district_boxes, region_mask):
    H, W = native_shape
    y0s, y1s, x0s, x1s = [], [], [], []
    for b in district_boxes:
        y0s.append(b[0]); y1s.append(b[1]); x0s.append(b[2]); x1s.append(b[3])
    if region_mask is not None and region_mask.any():
        ys, xs = np.where(region_mask)
        y0s.append(int(ys.min())); y1s.append(int(ys.max()))
        x0s.append(int(xs.min())); x1s.append(int(xs.max()))
    y0, y1, x0, x1 = min(y0s), max(y1s), min(x0s), max(x1s)
    hpad = int(round((y1 - y0) * PAD_FRAC)) + 5
    wpad = int(round((x1 - x0) * PAD_FRAC)) + 5
    return (max(0, y0 - hpad), min(H - 1, y1 + hpad), max(0, x0 - wpad), min(W - 1, x1 + wpad))


def build_plate(slug, sheet_report, world):
    spec = SHEETS[slug]
    H, W = sheet_report["native_shape_hw"]
    z_native = np.load(spec["heights"], mmap_mode="r")
    pz = np.load(spec["partition"])
    cls_native = pz["cls"]
    land_native = pz["land_final"]

    with np.load(HERE / "fjord_districts_v1.npz") as LD:
        label_native = LD[slug]

    region_native = None
    if spec["existing_region"] is not None:
        with np.load(spec["existing_region"]) as er:
            region_native = er["region"]

    districts = sheet_report["districts"]
    boxes = [d["bbox_native_yxyx"] for d in districts]
    region_mask_full = (region_native > 0) if region_native is not None else None
    y0, y1, x0, x1 = union_bbox((H, W), boxes, region_mask_full)

    geo = G3.sheet_geom(slug)
    dy_km, dx_km = geo.mean_step_km()
    height_km = (y1 - y0) * abs(dy_km)
    width_km = (x1 - x0) * abs(dx_km)
    km_per_px = max(height_km, width_km) / TARGET_MAXPX
    km_per_px = float(np.clip(km_per_px, KM_PER_PX_MIN, KM_PER_PX_MAX))

    yc, xc = (y0 + y1) / 2.0, (x0 + x1) / 2.0
    lat0, lon0 = geo.latlon(np.array([yc]), np.array([xc]))
    lat0, lon0 = float(lat0[0]), float(lon0[0])

    lat2d, lon2d, y_km, x_km, shape = D.local_latlon_grid(lat0, lon0, height_km, width_km, km_per_px,
                                                           D.CEAROI_KM_PER_DEG_LAT)
    z2d, cov, yfrac, xfrac = D.sample_sheet_elevation(geo, z_native, lat2d, lon2d)
    cls2d = D.sample_sheet_nearest(geo, cls_native, yfrac, xfrac, cov)
    land2d = D.sample_sheet_nearest(geo, land_native, yfrac, xfrac, cov)
    water2d = np.isin(cls2d, (0, 1)) & ~land2d
    district2d = D.sample_sheet_nearest(geo, label_native, yfrac, xfrac, cov)
    region2d = D.sample_sheet_nearest(geo, region_native, yfrac, xfrac, cov) if region_native is not None else None

    rgb = np.zeros(z2d.shape + (3,), np.float32)
    land_mask = cov & ~water2d
    rgb[land_mask] = D.colorize_land(z2d[land_mask])
    rgb[water2d & cov] = D.MODEL_WATER_PLACEHOLDER_COLOR
    sh = D.hillshade(np.where(np.isnan(z2d), 0.0, z2d), km_per_px, z_factor=1.0)
    shaded = D.shade_rgb(rgb, sh)
    shaded[~cov] = np.nan

    ny, nx = shape
    # Build the layout in INCHES first (so the main axes box's aspect exactly matches the data -- no letterboxing
    # blank space), then convert to the figure-fraction coordinates add_axes needs.
    fig_w = 13.0
    main_w_in = fig_w * 0.90
    main_h_in = main_w_in * (ny / nx)
    main_h_in = float(np.clip(main_h_in, 4.0, 22.0))
    margin_top_in, locator_h_in, gap_in, caption_h_in, margin_bot_in = 0.42, 1.25, 0.18, 2.3, 0.15
    fig_h = margin_top_in + locator_h_in + gap_in + main_h_in + caption_h_in + margin_bot_in
    fig = plt.figure(figsize=(fig_w, fig_h))

    ax_top = 1.0 - (margin_top_in + locator_h_in + gap_in) / fig_h
    ax_h = main_h_in / fig_h
    ax = fig.add_axes([0.06, ax_top - ax_h, 0.90, ax_h])
    ax.imshow(shaded, origin="upper", interpolation="nearest")
    ax.set_aspect("equal")
    D.graticule(ax, lat2d, lon2d, n=5)
    D.scalebar(ax, km_per_px)
    D.hatch_missing(ax, cov, None)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"{slug} -- model terrain (colour relief + z=1 hillshade)", fontsize=11, weight="bold")

    for dd in districts:
        did = dd["id"]
        n = int(did.rsplit("-", 1)[-1])
        mask = (district2d == n).astype(float)
        if mask.max() > 0:
            ax.contour(mask, levels=[0.5], colors="red", linewidths=1.8, origin="upper")
            fy, fx = np.where(mask > 0.5)
            if len(fy):
                ax.text(float(fx.mean()), float(fy.mean()), did, color="white", fontsize=8.5, weight="bold",
                        ha="center", va="center", zorder=8,
                        bbox=dict(boxstyle="round,pad=0.2", fc="red", ec="none", alpha=0.85))
    if region2d is not None:
        rmask = (region2d > 0).astype(float)
        if rmask.max() > 0:
            ax.contour(rmask, levels=[0.5], colors="#d9c400", linewidths=1.8, linestyles="dashed", origin="upper")

    handles = [Line2D([0], [0], color="red", lw=2, label="extracted district outline (this task), id labelled")]
    if region2d is not None and (region2d > 0).any():
        handles.append(Line2D([0], [0], color="#d9c400", lw=2, ls="--", label="existing fjord region (previous)"))
    ax.legend(handles=handles, loc="lower left", fontsize=8, framealpha=0.85)

    # locator: TOP-RIGHT margin, in its own inches-sized slot above the main axes and well clear of the suptitle
    # (the brief's "move the locator" -- world_locator() takes its rect from the caller; this is that rect).
    locator_bottom = ax_top + gap_in / fig_h
    locator_w = locator_h_in / (fig_w * (world[0].shape[0] / world[0].shape[1]))
    D.world_locator(fig, [0.97 - locator_w, locator_bottom, locator_w], world, geo, y0, y1, x0, x1, slug=slug)

    comp = sheet_report["existing_region"]
    lines = [
        f"{slug.upper()}: author-circled fjord district(s) vs. the model's own terrain, footprint "
        f"{height_km:.0f} x {width_km:.0f} km at {km_per_px:.2f} km/px ({nx} x {ny} px), padded "
        f"{PAD_FRAC*100:.0f}% around the extracted outline(s){' and the existing fjord region' if region2d is not None else ''}.",
    ]
    for dd in districts:
        lines.append(f"  {dd['id']}: land {dd['area_km2']['land']:,.0f} km2, sea {dd['area_km2']['sea']:,.0f} km2, "
                      f"total {dd['area_km2']['total']:,.0f} km2; centroid {dd['centroid']['lat']:.3f}N "
                      f"{dd['centroid']['lon']:.3f}E; gap-closing radius {dd['gap_closing_r_px']} px "
                      f"(largest gap closed <= {dd['largest_gap_closed_px']:.0f} px, {dd['num_raw_fragments']} raw "
                      f"ink fragment(s)).")
    if comp is not None:
        lines.append(f"  vs. the existing fjord region: overlap {comp['overlap_km2']:,.0f} km2; existing area NOT "
                      f"circled {comp['existing_not_circled_km2']:,.0f} km2; newly circled area "
                      f"{comp['newly_circled_km2']:,.0f} km2 (existing total {comp['existing_total_km2']:,.0f} km2).")
    else:
        lines.append("  no existing fjord region exists for this sheet to compare against.")
    lines.append("Land/sea split from the partition's own land_final field (R44 convention: includes lakes and "
                  "channels). QUESTION: Is this your district (red)? Yellow = the previous fjord region, if different.")
    cap = "\n".join(lines)
    cap_top = (ax_top - ax_h) - 0.12 / fig_h
    fig.text(0.03, cap_top, cap, fontsize=8.6, va="top", ha="left", wrap=True,
              bbox=dict(boxstyle="round", fc="#f6f6f2", ec="0.6"))
    fig.suptitle(f"{slug} fjord district(s) -- confirmation plate (R117-2)", fontsize=13, weight="bold",
                 y=1.0 - 0.22 / fig_h)

    out_path = PLATES / f"{slug}_fjord_district_confirmation_v1.png"
    fig.savefig(out_path, dpi=135, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    pz.close()
    return out_path, dict(footprint_km=[height_km, width_km], km_per_px=km_per_px, bbox_native_yxyx=[y0, y1, x0, x1],
                          center_latlon=[lat0, lon0])


def main():
    report = json.loads((HERE / "fjord_districts_v1.json").read_text(encoding="utf-8"))
    world = D.load_world()
    out = {}
    only = sys.argv[1:] if len(sys.argv) > 1 else list(SHEETS)
    for slug in only:
        print("building", slug, flush=True)
        path, meta = build_plate(slug, report["sheets"][slug], world)
        out[slug] = dict(plate=str(path), **meta)
        print("  wrote", path, flush=True)
    (HERE / "confirmation_plates_v1.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
