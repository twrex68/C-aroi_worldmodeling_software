"""run_plates2.py -- S13 W1 deliverable 5 REBUILD: the two CONFIRMATION plates (LP, Arisca-Ulthwain), R117-2
contract (locator / scale bar / lat-lon / legend / the question), showing the FINAL labels (from the author's
corrected split line) with the author's own line overlaid, per the brief step 4. Adapted from the predecessor's
run_plates.py (same furniture/layout; the fitted-crest-line overlay is replaced by the authored-line overlay,
drawn from the SAME knots the build step extracted, so what is plotted is exactly what was extracted -- not a
re-fit)."""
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
import cid_lib2 as L
import cearoi_metric_v1 as M  # noqa: E402

WORKDIR = Path(__file__).resolve().parent
PRED = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_CID")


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


def build_plate(slug, west_id, west_name, east_id, east_name, row_native, col_native,
                 deviation, question, note, out_path):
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

    # the AUTHOR's own line (as extracted, same knots the build used -- no re-fit), scaled to the downsampled grid
    rows_ds = row_native / f
    col_ds = col_native / f

    g = L.geom_for(slug, H, W)
    lat_of_row, _ = g.latlon(np.arange(H, dtype=np.float64), np.zeros(H))
    _, lon_of_col = g.latlon(np.zeros(W), np.arange(W, dtype=np.float64))
    lat_ticks, lat_step = nice_ticks(float(lat_of_row.min()), float(lat_of_row.max()))
    lon_ticks, lon_step = nice_ticks(float(lon_of_col.min()), float(lon_of_col.max()))
    row_of_lat = np.interp(lat_ticks, lat_of_row[::-1], np.arange(H)[::-1])
    col_of_lon = np.interp(lon_ticks, lon_of_col, np.arange(W))

    ar = L.row_area_km2(slug, H, W)
    km_per_px_mid = float(np.sqrt(ar[H // 2]))
    bar_km = 500.0
    bar_px_native = bar_km / km_per_px_mid
    bar_px_ds = bar_px_native / f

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
    ax.plot(col_ds, rows_ds, color="#e0c800", linewidth=2.2, linestyle="-", zorder=5,
            path_effects=None, label="author's line (R126), as extracted")
    ax.set_xlim(0, Wd)
    ax.set_ylim(Hd, 0)
    ax.set_xticks(col_of_lon / f)
    ax.set_xticklabels([f"{v:.0f}\u00b0" for v in lon_ticks], fontsize=8)
    ax.set_yticks(row_of_lat / f)
    ax.set_yticklabels([f"{v:.0f}\u00b0" for v in lat_ticks], fontsize=8)
    ax.tick_params(length=3)
    for v in col_of_lon / f:
        ax.axvline(v, color="k", alpha=0.12, linewidth=0.6, zorder=1)
    for v in row_of_lat / f:
        ax.axhline(v, color="k", alpha=0.12, linewidth=0.6, zorder=1)
    ax.set_title(f"{slug} -- CONFIRMATION (R126): {west_name} / {east_name}", fontsize=13)

    x0, y0 = Wd * 0.04, Hd * 0.96
    ax.plot([x0, x0 + bar_px_ds], [y0, y0], color="black", linewidth=3, zorder=7)
    ax.plot([x0, x0], [y0 - Hd * 0.01, y0 + Hd * 0.01], color="black", linewidth=3, zorder=7)
    ax.plot([x0 + bar_px_ds, x0 + bar_px_ds], [y0 - Hd * 0.01, y0 + Hd * 0.01], color="black", linewidth=3, zorder=7)
    ax.text(x0 + bar_px_ds / 2, y0 - Hd * 0.02, f"{bar_km:.0f} km (approx., mid-sheet latitude)",
            ha="center", va="bottom", fontsize=8)

    west_patch = mpatches.Patch(color=tuple(tint_west * 0.75), label=f"{west_name} (west)")
    east_patch = mpatches.Patch(color=tuple(tint_east * 0.75), label=f"{east_name} (east)")
    sea_patch = mpatches.Patch(color=tuple(sea_color), label="sea / non-land")
    line_proxy = mlines.Line2D([], [], color="#e0c800", linewidth=2.2, label="author's line (R126), as extracted")
    ax.legend(handles=[west_patch, east_patch, sea_patch, line_proxy],
              loc="lower right", fontsize=8, framealpha=0.9)

    lax = fig.add_axes([ax_left + ax_w * 0.68, ax_bottom + ax_h + top_in * 0.25 / fig_h,
                         ax_w * 0.30, top_in * 0.55 / fig_h])
    lax.set_xlim(0, 360)
    lax.set_ylim(-M.WORLD_LAT_MAX, M.WORLD_LAT_MAX)
    lax.add_patch(mpatches.Rectangle((0, -M.WORLD_LAT_MAX), 360, 2 * M.WORLD_LAT_MAX,
                                      facecolor="#dddddd", edgecolor="none"))
    lon_lo, lon_hi = float(lon_of_col.min()), float(lon_of_col.max())
    lat_lo, lat_hi = float(lat_of_row.min()), float(lat_of_row.max())
    lax.add_patch(mpatches.Rectangle((lon_lo, min(lat_lo, lat_hi)), lon_hi - lon_lo, abs(lat_hi - lat_lo),
                                      facecolor="#e0c800", edgecolor="black", linewidth=0.8))
    lax.set_xticks([]); lax.set_yticks([])
    lax.set_title("locator (simplified world frame\u2014no coastline available)", fontsize=6.5)

    tick_gap_in, bottom_pad_in = 0.42, 0.12
    text_in = bottom_in - tick_gap_in - bottom_pad_in
    tax = fig.add_axes([ax_left, bottom_pad_in / fig_h, ax_w, text_in / fig_h])
    tax.axis("off")
    txt = (f"QUESTION: {question}\n\n"
           f"{note}\n\n"
           f"Line-to-boundary deviation (native px / display px, this plate's {f}x downsample): "
           f"median {deviation['dev_native_px']['p50']:.1f}/{deviation['dev_display_px']['p50']:.2f}, "
           f"p95 {deviation['dev_native_px']['p95']:.1f}/{deviation['dev_display_px']['p95']:.2f}, "
           f"max {deviation['dev_native_px']['max']:.1f}/{deviation['dev_display_px']['max']:.2f} "
           f"(worst rows: hand-drawn line vs. fine coastline detail; see run_report2.json). "
           f"Hillshade: native-resolution elev_integrity ({slug}, drainage_integrity_20261001_c2), block-mean "
           f"downsampled {f}x for display. All thresholds [PROPOSED] -- see run_report2.json / "
           f"continent_summary2.json / deviation_report.json.")
    tax.text(0, 1, txt, fontsize=9, va="top", wrap=True)

    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def knots_for(slug, H, W, corrected_path, draft_path):
    corr_rgb, draft_rgb, diff, _ = L.registration_diff(corrected_path, draft_path)
    return L.authored_knots_native(slug, H, W, corr_rgb, diff)


def main():
    deviation = json.loads((WORKDIR / "deviation_report.json").read_text(encoding="utf-8"))

    row_native, col_native, _ = knots_for(
        "lp", 7572, 8192,
        L.ROOT / "Review" / "Cearoi reference images" / "lp_continent_split_plate- corrected.png",
        PRED / "lp_continent_split_plate.png")
    out1 = build_plate(
        "lp", 1, "Lishan", 2, "Palantine", row_native, col_native, deviation["lp"],
        question="Confirm: is this the Lishan/Palantine split, matching your corrected yellow line on "
                  "lp_continent_split_plate- corrected.png?",
        note="The line shown is the author's own stroke from the corrected reference plate (hue/sat colour "
             "test on the registration diff vs. the draft plate; see run_report2.json 'line_extraction'), "
             "mapped to native cells by inverting run_plates.py's exact figure transform -- not a re-fit. "
             "Labels are by two_sided_split (barrier at this line, nearest-seed for the rest) -- unchanged "
             "from the predecessor's method, per R126.",
        out_path=WORKDIR / "lp_continent_split_plate_CONFIRM.png")

    row_native2, col_native2, _ = knots_for(
        "arisca_ulthwain", 4722, 8192,
        L.ROOT / "Review" / "Cearoi reference images" / "arisca_ulthwain_continent_split_plate corrected.png",
        PRED / "arisca_ulthwain_continent_split_plate.png")
    out2 = build_plate(
        "arisca_ulthwain", 1, "Ulthwain", 2, "Arisca", row_native2, col_native2, deviation["arisca_ulthwain"],
        question="Confirm: is this the Ulthwain/Arisca split, matching your corrected yellow line on "
                  "arisca_ulthwain_continent_split_plate corrected.png?",
        note="The line shown is the author's own stroke from the corrected reference plate (hue/sat colour "
             "test on the registration diff vs. the draft plate; see run_report2.json 'line_extraction'), "
             "mapped to native cells by inverting run_plates.py's exact figure transform -- not a re-fit. "
             "Labels are by two_sided_split (barrier at this line, nearest-seed for the rest) -- unchanged "
             "from the predecessor's method, per R126.",
        out_path=WORKDIR / "arisca_ulthwain_continent_split_plate_CONFIRM.png")
    print("wrote", out1)
    print("wrote", out2)


if __name__ == "__main__":
    main()
