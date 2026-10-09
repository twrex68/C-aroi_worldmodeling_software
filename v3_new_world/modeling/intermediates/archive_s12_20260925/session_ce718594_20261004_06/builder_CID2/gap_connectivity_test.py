"""Does the author's drawn line, taken EXACTLY as drawn (no extension at all beyond its own row range), already
separate the mainland into two components? If yes, no extension is structurally required there (any land
further out is already naturally disconnected -- a real coastline/narrows -- regardless of what we'd paint as
"col_line" there). If no (west and east are still one connected blob through the un-cut gap rows), we need to
find the SMALLEST extension (by holding the nearest knot's column flat) that resolves the merge, then report
that distance via cearoi_metric_v1.gc_km, so it can be checked against the ~50 km auto-bridge threshold.
"""
import json
import sys
from pathlib import Path

import numpy as np
import scipy.ndimage as ndi
from PIL import Image

ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
MOD = ROOT / "v3_new_world" / "modeling"
SCRIPTS = MOD / "scripts"
sys.path.insert(0, str(SCRIPTS))
import cearoi_s12_sheet_geom_v3 as SG
import cearoi_metric_v1 as M

RF = MOD / "intermediates" / "rf1"
PRED = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_CID")
WORKDIR = Path(__file__).resolve().parent

sys.path.insert(0, str(WORKDIR))
from plate_geom import PlateGeom

SHEETS = {
    "lp": dict(
        H=7572, W=8192,
        corrected=ROOT / "Review" / "Cearoi reference images" / "lp_continent_split_plate- corrected.png",
        draft=PRED / "lp_continent_split_plate.png",
        partition=RF / "partition_20261001_b1_cc_lp" / "lp_partition.npz",
    ),
    "arisca_ulthwain": dict(
        H=4722, W=8192,
        corrected=ROOT / "Review" / "Cearoi reference images" / "arisca_ulthwain_continent_split_plate corrected.png",
        draft=PRED / "arisca_ulthwain_continent_split_plate.png",
        partition=RF / "partition_20261001_b1_cc_arisca_ulthwain" / "arisca_ulthwain_partition.npz",
    ),
}
HUE_LO, HUE_HI, SAT_MIN = 25.0, 75.0, 0.20
CLOSE_ITER = 2


def load_rgb(path):
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8)


def rgb_to_hsv(rgb_u8):
    arr = rgb_u8.astype(np.float32) / 255.0
    maxc = arr.max(axis=-1); minc = arr.min(axis=-1); delta = maxc - minc
    s = np.where(maxc > 0, delta / np.where(maxc == 0, 1, maxc), 0.0)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    h = np.zeros_like(maxc)
    mask = delta > 1e-6
    rc = (maxc == r) & mask; gc = (maxc == g) & mask & ~rc; bc = (maxc == b) & mask & ~rc & ~gc
    h[rc] = ((g[rc] - b[rc]) / delta[rc]) % 6
    h[gc] = (b[gc] - r[gc]) / delta[gc] + 2
    h[bc] = (r[bc] - g[bc]) / delta[bc] + 4
    return h * 60.0, s


def knots_native(slug, info):
    corr = load_rgb(info["corrected"]); draft = load_rgb(info["draft"])
    diff = np.any(corr != draft, axis=-1)
    h, s = rgb_to_hsv(corr)
    yellow = diff & (h >= HUE_LO) & (h <= HUE_HI) & (s >= SAT_MIN)
    pg = PlateGeom(info["H"], info["W"])
    bbox_disp = pg.ax.get_window_extent()
    ax_top_row, ax_left_col = pg._disp_to_img(bbox_disp.x0, bbox_disp.y1)
    ax_bot_row, ax_right_col = pg._disp_to_img(bbox_disp.x1, bbox_disp.y0)
    axes_mask = np.zeros_like(yellow)
    r0, r1 = int(np.floor(ax_top_row)), int(np.ceil(ax_bot_row))
    c0, c1 = int(np.floor(ax_left_col)), int(np.ceil(ax_right_col))
    axes_mask[r0:r1, c0:c1] = True
    yellow = yellow & axes_mask
    closed = ndi.binary_closing(yellow, structure=np.ones((3, 3), bool), iterations=CLOSE_ITER)
    ys, xs = np.where(closed)
    y0, y1 = ys.min(), ys.max()
    knot_rows, knot_cols = [], []
    for row in range(y0, y1 + 1):
        cols = np.where(closed[row])[0]
        if len(cols):
            knot_rows.append(row); knot_cols.append(float(cols.mean()))
    row_native, col_native = pg.pixel_to_native(np.array(knot_rows, float), np.array(knot_cols))
    pg.close()
    order = np.argsort(row_native)
    return row_native[order], col_native[order]


def top_components(land_minus_barrier, n=4):
    structure = ndi.generate_binary_structure(2, 2)
    lbl, n_comp = ndi.label(land_minus_barrier, structure=structure)
    if n_comp == 0:
        return [], 0
    sizes = ndi.sum(np.ones_like(lbl, np.float64), lbl, index=np.arange(1, n_comp + 1))
    order = np.argsort(sizes)[::-1]
    return sizes[order][:n].tolist(), n_comp


def build_barrier(H, W, row_active, col_at_row, halfwidth):
    cols = np.arange(W)
    barrier = np.zeros((H, W), bool)
    for r in row_active:
        c = col_at_row[r]
        lo, hi = max(0, int(np.floor(c - halfwidth))), min(W, int(np.ceil(c + halfwidth)) + 1)
        barrier[r, lo:hi] = True
    return barrier


def main():
    out = {}
    for slug, info in SHEETS.items():
        H, W = info["H"], info["W"]
        d = np.load(info["partition"], allow_pickle=True)
        land = np.asarray(d["land_final"], bool)
        g = SG.sheet_geom(slug, H, W)
        row_native, col_native = knots_native(slug, info)
        r_lo, r_hi = int(round(row_native.min())), int(round(row_native.max()))
        r_lo = max(0, r_lo); r_hi = min(H - 1, r_hi)

        # dense per-row column for the DRAWN range only (linear interp between knots, which are already ~1/row)
        rows_drawn = np.arange(r_lo, r_hi + 1)
        col_drawn = np.interp(rows_drawn, row_native, col_native)
        col_at_row = {int(r): float(c) for r, c in zip(rows_drawn, col_drawn)}
        halfwidth = max(1.0, float(np.max(np.abs(np.diff(col_drawn))))) + 1.0

        barrier_no_ext = build_barrier(H, W, rows_drawn, col_at_row, halfwidth)
        sizes_no_ext, n_comp_no_ext = top_components(land & ~barrier_no_ext)
        total_land = int(land.sum())
        top2_share_no_ext = (sum(sizes_no_ext[:2]) / total_land) if len(sizes_no_ext) >= 2 else None

        entry = dict(
            total_land_px=total_land,
            drawn_row_range=[r_lo, r_hi], H=H,
            n_components_no_extension=n_comp_no_ext,
            top4_sizes_no_extension=sizes_no_ext,
            top2_share_no_extension=top2_share_no_ext,
        )

        # if the single largest component already dominates (e.g. > 0.5 of land all by itself while the next
        # biggest is comparatively tiny), that means west+east are STILL JOINED above/below the drawn range --
        # search for the minimal flat-hold extension (nearest-knot column held constant) that splits them.
        needs_ext_above = False
        needs_ext_below = False
        if len(sizes_no_ext) >= 1:
            # heuristic: "separated" means the 2nd largest component is a substantial fraction of the 1st
            # (comparable to the draft's own ~0.66-0.68 second/first ratio), not a sliver
            ratio = (sizes_no_ext[1] / sizes_no_ext[0]) if len(sizes_no_ext) >= 2 and sizes_no_ext[0] > 0 else 0.0
            entry["second_over_first_ratio_no_extension"] = ratio
            already_separated = ratio > 0.1  # [PROPOSED] threshold: a real 2nd mainland body, not a sliver island
            entry["already_separated_no_extension"] = already_separated

            if not already_separated:
                # search upward (above r_lo) and downward (below r_hi) independently, extending with the
                # NEAREST knot's column held flat, row by row, until the ratio recovers
                for direction, rng in (("above", range(r_lo - 1, -1, -1)), ("below", range(r_hi + 1, H))):
                    extended = dict(col_at_row)
                    found = None
                    hold_col = col_drawn[0] if direction == "above" else col_drawn[-1]
                    steps = 0
                    for r in rng:
                        extended[r] = hold_col
                        steps += 1
                        rows_active = np.array(sorted(extended.keys()))
                        barrier = build_barrier(H, W, rows_active, extended, halfwidth)
                        sizes, _ = top_components(land & ~barrier)
                        if len(sizes) >= 2 and sizes[0] > 0 and (sizes[1] / sizes[0]) > 0.1:
                            found = dict(extra_rows=steps, stop_row=r, ratio=sizes[1] / sizes[0],
                                         top2=sizes[:2])
                            break
                        if steps > 3000:
                            found = dict(extra_rows=steps, stop_row=r, note="gave up after 3000 rows, still merged")
                            break
                    if found:
                        r_edge = r_lo if direction == "above" else r_hi
                        lat_edge, lon_edge = g.latlon(np.array([float(r_edge)]), np.array([hold_col]))
                        lat_stop, lon_stop = g.latlon(np.array([float(found["stop_row"])]), np.array([hold_col]))
                        found["gc_km"] = float(M.gc_km(lat_edge[0], lon_edge[0], lat_stop[0], lon_stop[0]))
                        entry[f"extension_{direction}"] = found
                        if direction == "above":
                            needs_ext_above = True
                        else:
                            needs_ext_below = True
        entry["needs_extension_above"] = needs_ext_above
        entry["needs_extension_below"] = needs_ext_below
        out[slug] = entry
    with open(WORKDIR / "gap_connectivity_test.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
