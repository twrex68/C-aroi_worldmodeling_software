"""run_plates.py -- S13 W1 deliverable 5: the two confirmation plates (LP, Arisca-Ulthwain), R117-2 contract
(locator / scale bar / lat-lon / legend / the question), boundary line over a native-resolution hillshade of the
candidate surface. No v1 diag-render import (confirmed broken: cearoi_diag_render_v1 is not importable --
ModuleNotFoundError, not present anywhere under v3_new_world/modeling); this is an independent, from-scratch
renderer, native-resolution hillshade DOWNSAMPLED (never upsampled) for display.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import matplotlib.patches as mpatches
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cid_lib as L
import cearoi_metric_v1 as M  # noqa: E402  (WORLD_LAT_MAX, KM_PER_DEG -- scripts/ on sys.path via cid_lib)

WORKDIR = Path(__file__).resolve().parent


def hillshade(z, az_deg=315.0, alt_deg=45.0):
    gy, gx = np.gradient(z.astype(np.float32))
    slope = np.pi / 2 - np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    az = np.deg2rad(360.0 - az_deg + 90.0)
    alt = np.deg2rad(alt_deg)
    shaded = np.sin(alt) * np.sin(slope) + np.cos(alt) * np.cos(slope) * np.cos(az - aspect)
    return np.clip(shaded, 0.0, 1.0)


def block_mean(a, f):
    if f <= 1:
        return a
    H, W = a.shape
    H2, W2 = H - H % f, W - W % f
    a = a[:H2, :W2]
    return a.reshape(H2 // f, f, W2 // f, f).mean(axis=(1, 3))


def nice_ticks(lo, hi, step_candidates=(1, 2, 5, 10, 15, 20)):
    span = hi - lo
    for s in step_candidates:
        if span / s <= 10:
            step = s
            break
    else:
        step = step_candidates[-1]
    start = np.ceil(min(lo, hi) / step) * step
    vals = np.arange(start, max(lo, hi), step)
    return vals, step


def build_plate(slug, west_id, west_name, east_id, east_name, question, match_caveat, out_path):
    elev_path = L.RF / f"drainage_integrity_20261001_c2_{slug}" / f"{slug}_elev_integrity.npy"
    elev = np.load(elev_path, mmap_mode="r")
    H, W = elev.shape
    cid = np.load(WORKDIR / f"{slug}_continent_ids.npy")
    assert cid.shape == (H, W), (cid.shape, (H, W))
    land = cid > 0

    f = max(1, round(max(H, W) / 1800.0))
    elev_ds = block_mean(np.asarray(elev, dtype=np.float32), f)
    land_ds = block_mean(land.astype(np.float32), f) > 0.5
    west_ds = block_mean((cid == west_id).astype(np.float32), f)
    east_ds = block_mean((cid == east_id).astype(np.float32), f)
    cid_ds = np.where(west_ds >= east_ds, west_id, east_id)
    Hd, Wd = land_ds.shape

    shade = hillshade(np.where(land_ds, elev_ds, 0.0))
    land_gray = 0.30 + 0.60 * shade
    sea_color = np.array([0.70, 0.82, 0.90], np.float32)
    tint_west = np.array([1.00, 0.82, 0.55], np.float32)
    tint_east = np.array([0.60, 0.78, 1.00], np.float32)
    rgb = np.empty((Hd, Wd, 3), np.float32)
    for c in range(3):
        tinted = np.where(cid_ds == west_id, land_gray * tint_west[c], land_gray * tint_east[c])
        rgb[..., c] = np.where(land_ds, tinted, sea_color[c])
    rgb = np.clip(rgb, 0, 1)

    # the fitted crest/split line, from run_report.json, scaled to the downsampled grid
    report = json.loads((WORKDIR / "run_report.json").read_text(encoding="utf-8"))
    fit = report["sheets"][slug]["crest_line_fit"]
    rows_native = np.arange(H, dtype=np.float64)
    col_native = np.clip(fit["a"] * rows_native + fit["b"], 0, W - 1)
    rows_ds = rows_native / f
    col_ds = col_native / f
    row_range_ds = np.array(fit["row_range_px"]) / f  # the range's own occupied extent (solid); rest is extension

    # geometry: lat(row), lon(col) -- both separable (no rotation) for these affine sheets (verified numerically)
    g = L.geom_for(slug, H, W)
    lat_of_row, _ = g.latlon(np.arange(H, dtype=np.float64), np.zeros(H))
    _, lon_of_col = g.latlon(np.zeros(W), np.arange(W, dtype=np.float64))
    lat_ticks, lat_step = nice_ticks(float(lat_of_row.min()), float(lat_of_row.max()))
    lon_ticks, lon_step = nice_ticks(float(lon_of_col.min()), float(lon_of_col.max()))
    # invert lat_of_row (monotonic decreasing with row) / lon_of_col (monotonic increasing with col) for tick pixel pos
    row_of_lat = np.interp(lat_ticks, lat_of_row[::-1], np.arange(H)[::-1])
    col_of_lon = np.interp(lon_ticks, lon_of_col, np.arange(W))

    # scale bar: km per native pixel at the sheet's row-area (sqrt of area_km2, a draft approximation -- cells are
    # not exactly square, but close enough for a 100/500-km reference bar on a confirmation plate)
    ar = L.row_area_km2(slug, H, W)
    km_per_px_mid = float(np.sqrt(ar[H // 2]))
    bar_km = 500.0
    bar_px_native = bar_km / km_per_px_mid
    bar_px_ds = bar_px_native / f

    # size the figure to the sheet's own aspect ratio (LP is tallish, AU is wide) to avoid letterboxing
    image_aspect = Hd / Wd
    axes_w_in = 10.2
    axes_h_in = max(4.0, axes_w_in * image_aspect)
    top_in, bottom_in, side_in = 1.3, 3.1, 0.6
    fig_w = axes_w_in + 2 * side_in
    fig_h = axes_h_in + top_in + bottom_in
    ax_left, ax_bottom = side_in / fig_w, bottom_in / fig_h
    ax_w, ax_h = axes_w_in / fig_w, axes_h_in / fig_h

    fig = plt.figure(figsize=(fig_w, fig_h))
    ax = fig.add_axes([ax_left, ax_bottom, ax_w, ax_h])
    ax.imshow(rgb, interpolation="nearest")
    ax.plot(col_ds, rows_ds, color="#d61f1f", linewidth=2.2, linestyle="-", zorder=5,
            label="fitted range crest, extended to coasts")
    # mark the solid (datum) extent of the range vs. the extrapolated (extended) part
    solid = (rows_ds >= row_range_ds[0]) & (rows_ds <= row_range_ds[1])
    ax.plot(col_ds[solid], rows_ds[solid], color="#8a0e0e", linewidth=4.0, linestyle="-", zorder=6,
            label="range footprint (datum rows)")
    ax.set_xlim(0, Wd)
    ax.set_ylim(Hd, 0)
    ax.set_xticks(col_of_lon / f)
    ax.set_xticklabels([f"{v:.0f}°" for v in lon_ticks], fontsize=8)
    ax.set_yticks(row_of_lat / f)
    ax.set_yticklabels([f"{v:.0f}°" for v in lat_ticks], fontsize=8)
    ax.tick_params(length=3)
    for v in col_of_lon / f:
        ax.axvline(v, color="k", alpha=0.12, linewidth=0.6, zorder=1)
    for v in row_of_lat / f:
        ax.axhline(v, color="k", alpha=0.12, linewidth=0.6, zorder=1)
    ax.set_title(f"{slug} -- DRAFT continent split ({west_name} / {east_name})", fontsize=13)

    # scale bar (bottom-left of main axes, in data coords)
    x0, y0 = Wd * 0.04, Hd * 0.96
    ax.plot([x0, x0 + bar_px_ds], [y0, y0], color="black", linewidth=3, zorder=7)
    ax.plot([x0, x0], [y0 - Hd * 0.01, y0 + Hd * 0.01], color="black", linewidth=3, zorder=7)
    ax.plot([x0 + bar_px_ds, x0 + bar_px_ds], [y0 - Hd * 0.01, y0 + Hd * 0.01], color="black", linewidth=3, zorder=7)
    ax.text(x0 + bar_px_ds / 2, y0 - Hd * 0.02, f"{bar_km:.0f} km (approx., mid-sheet latitude)",
            ha="center", va="bottom", fontsize=8)

    # legend
    west_patch = mpatches.Patch(color=tuple(tint_west * 0.75), label=f"{west_name} (west)")
    east_patch = mpatches.Patch(color=tuple(tint_east * 0.75), label=f"{east_name} (east)")
    sea_patch = mpatches.Patch(color=tuple(sea_color), label="sea / non-land")
    line_proxy = mlines.Line2D([], [], color="#8a0e0e", linewidth=4, label="range footprint (datum rows)")
    line_proxy2 = mlines.Line2D([], [], color="#d61f1f", linewidth=2.2, label="fitted line, extended to coasts")
    ax.legend(handles=[west_patch, east_patch, sea_patch, line_proxy, line_proxy2],
              loc="lower right", fontsize=8, framealpha=0.9)

    # locator inset: simplified world-frame box (lat -84.375..84.375, lon 0..360) showing this sheet's footprint.
    # NOT a full world coastline (none was available to this builder in the time budget) -- labelled as such.
    lax = fig.add_axes([ax_left + ax_w * 0.68, ax_bottom + ax_h + top_in * 0.25 / fig_h,
                         ax_w * 0.30, top_in * 0.55 / fig_h])
    lax.set_xlim(0, 360)
    lax.set_ylim(-M.WORLD_LAT_MAX, M.WORLD_LAT_MAX)
    lax.add_patch(mpatches.Rectangle((0, -M.WORLD_LAT_MAX), 360, 2 * M.WORLD_LAT_MAX,
                                      facecolor="#dddddd", edgecolor="none"))
    lon_lo, lon_hi = float(lon_of_col.min()), float(lon_of_col.max())
    lat_lo, lat_hi = float(lat_of_row.min()), float(lat_of_row.max())
    lax.add_patch(mpatches.Rectangle((lon_lo, min(lat_lo, lat_hi)), lon_hi - lon_lo, abs(lat_hi - lat_lo),
                                      facecolor="#d61f1f", edgecolor="black", linewidth=0.8))
    lax.set_xticks([]); lax.set_yticks([])
    lax.set_title("locator (simplified world frame—no coastline available)", fontsize=6.5)

    # question + caveats text block (leave a tick-label gap directly under the main axes)
    tick_gap_in, bottom_pad_in = 0.42, 0.12
    text_in = bottom_in - tick_gap_in - bottom_pad_in
    tax = fig.add_axes([ax_left, bottom_pad_in / fig_h, ax_w, text_in / fig_h])
    tax.axis("off")
    txt = (f"QUESTION: {question}\n\n"
           f"{match_caveat}\n\n"
           f"Hillshade: native-resolution elev_integrity ({slug}, drainage_integrity_20261001_c2), "
           f"block-mean downsampled {f}x for display (never upsampled). "
           f"Split method and all thresholds [PROPOSED] — see run_report.json / continent_summary.json.")
    tax.text(0, 1, txt, fontsize=9, va="top", wrap=True)

    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def main():
    out1 = build_plate(
        "lp", 1, "Lishan", 2, "Palantine",
        question="Is this the Lishan/Palantine split line (crest of LP-E008, the R35-4 L2 datum, extended "
                  "straight to the north and south coasts)? Is Lishan correctly the WEST half and Palantine "
                  "the EAST half (per canon_final/02_geology_and_tectonics_NARRATIVE.md)?",
        match_caveat="LP-E008 / class D02 (districts_20260920_v9), v6_instance 8 -- DIRECT ID match to the "
                      "brief's named L2 datum, not a proposed guess. The crest line itself is a single linear "
                      "fit through the range's per-row block centroids (resid RMS 77 px / resid max 144 px, "
                      "against the range's own 336-px east-west spread) -- a simplification; the DARK red "
                      "segment is the range's actual footprint rows, the BRIGHT red line is the fit extended "
                      "to the coasts.",
        out_path=WORKDIR / "lp_continent_split_plate.png")
    out2 = build_plate(
        "arisca_ulthwain", 1, "Ulthwain", 2, "Arisca",
        question="Which lobe is Arisca and which is Ulthwain? [PROPOSED] reading: WEST = Ulthwain, EAST = "
                  "Arisca, per canon_final (‘Ulthwain west, Arisca east, author-confirmed’). Is the "
                  "boundary itself -- matched to district ARISCA_ULTHWAIN-E018 / atlas AU-R01, the sheet's "
                  "largest range and only candidate noted as a ‘collision front’ -- the intended B6 / "
                  "Meridian Suture / ‘Ridgeline’? NOTE an unresolved source conflict: canon_final calls "
                  "B6 a continental-collision suture; CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md calls the same B6 an "
                  "author-locked ACTIVE RIFT. Not adjudicated by this builder.",
        match_caveat="[PROPOSED MATCH] ARISCA_ULTHWAIN-E018 (districts_20260920_v10), v6_instance 18 -- no "
                      "explicit 'B6' tag exists in the district/range-atlas data; matched by elimination (largest "
                      "of only 4 ranges, noted 'collision front...Y-shaped system', fabric grain ~86.5° "
                      "matching canon's 'sharply east-west range'). The linear fit is a POOR approximation of "
                      "this Y-shaped front (resid RMS 244 px / max 847 px against a 1036-px spread) -- treat the "
                      "fitted line as indicative only; the two-sided split still separates 95% of land cleanly "
                      "because the landmass itself has a waist there, which the Euclidean-nearest-seed step "
                      "(not the line fit alone) is what actually resolves.",
        out_path=WORKDIR / "arisca_ulthwain_continent_split_plate.png")
    print("wrote", out1)
    print("wrote", out2)


if __name__ == "__main__":
    main()
