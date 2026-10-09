"""Diagnostic run of the yellow-stroke extraction (step 2 of the brief), before wiring it into the production
build. Reports: yellow mask size, per-row knot coverage before/after morphological closing, gap locations, and
the resulting native (row, col) knot list's basic shape, for both LP and Arisca-Ulthwain."""
import json
from pathlib import Path

import numpy as np
import scipy.ndimage as ndi
from PIL import Image

from plate_geom import PlateGeom

ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
PRED = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_CID")
WORKDIR = Path(__file__).resolve().parent

SHEETS = {
    "lp": dict(
        H=7572, W=8192,
        corrected=ROOT / "Review" / "Cearoi reference images" / "lp_continent_split_plate- corrected.png",
        draft=PRED / "lp_continent_split_plate.png",
    ),
    "arisca_ulthwain": dict(
        H=4722, W=8192,
        corrected=ROOT / "Review" / "Cearoi reference images" / "arisca_ulthwain_continent_split_plate corrected.png",
        draft=PRED / "arisca_ulthwain_continent_split_plate.png",
    ),
}

HUE_LO, HUE_HI, SAT_MIN = 25.0, 75.0, 0.20  # [PROPOSED] tuned against the actual diff-pixel distribution
CLOSE_ITER = 2  # [PROPOSED] binary_closing iterations with a 3x3 structure (bridges <=2px plate-pixel gaps)


def load_rgb(path):
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8)


def rgb_to_hsv(rgb_u8):
    arr = rgb_u8.astype(np.float32) / 255.0
    maxc = arr.max(axis=-1)
    minc = arr.min(axis=-1)
    delta = maxc - minc
    s = np.where(maxc > 0, delta / np.where(maxc == 0, 1, maxc), 0.0)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    h = np.zeros_like(maxc)
    mask = delta > 1e-6
    rc = (maxc == r) & mask
    gc = (maxc == g) & mask & ~rc
    bc = (maxc == b) & mask & ~rc & ~gc
    h[rc] = ((g[rc] - b[rc]) / delta[rc]) % 6
    h[gc] = (b[gc] - r[gc]) / delta[gc] + 2
    h[bc] = (r[bc] - g[bc]) / delta[bc] + 4
    h = h * 60.0
    return h, s


def main():
    out = {}
    for slug, info in SHEETS.items():
        corr = load_rgb(info["corrected"])
        draft = load_rgb(info["draft"])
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
        yellow_in_axes = yellow & axes_mask
        n_outside_axes = int((yellow & ~axes_mask).sum())

        ys, xs = np.where(yellow_in_axes)
        y0, y1 = ys.min(), ys.max()
        rows_total = y1 - y0 + 1
        rows_with_before = len(np.unique(ys))

        closed = ndi.binary_closing(yellow_in_axes, structure=np.ones((3, 3), bool), iterations=CLOSE_ITER)
        ys2, xs2 = np.where(closed)
        rows_with_after = len(np.unique(ys2[(ys2 >= y0) & (ys2 <= y1)]))

        # per-row centroid column (post-closing), within the original bbox rows
        knot_rows, knot_cols = [], []
        for row in range(y0, y1 + 1):
            cols = np.where(closed[row])[0]
            if len(cols):
                knot_rows.append(row)
                knot_cols.append(float(cols.mean()))
        knot_rows = np.array(knot_rows)
        knot_cols = np.array(knot_cols)
        # find gap rows (within bbox) still missing after closing
        all_rows = set(range(y0, y1 + 1))
        present_rows = set(knot_rows.tolist())
        missing_rows = sorted(all_rows - present_rows)
        # group consecutive missing rows into runs
        runs = []
        for r in missing_rows:
            if runs and r == runs[-1][-1] + 1:
                runs[-1].append(r)
            else:
                runs.append([r])

        row_native, col_native = pg.pixel_to_native(knot_rows.astype(float), knot_cols)
        pg.close()

        out[slug] = dict(
            n_yellow_in_axes=int(yellow_in_axes.sum()),
            n_yellow_outside_axes=n_outside_axes,
            img_row_bbox=[int(y0), int(y1)],
            rows_total_in_bbox=int(rows_total),
            rows_with_knot_before_closing=rows_with_before,
            rows_with_knot_after_closing=rows_with_after,
            missing_row_runs_after_closing=[[r[0], r[-1]] for r in runs],
            n_knots=len(knot_rows),
            row_native_range=[float(row_native.min()), float(row_native.max())] if len(row_native) else None,
            col_native_range=[float(col_native.min()), float(col_native.max())] if len(col_native) else None,
            sheet_H=info["H"],
            first_10_native=[[float(a), float(b)] for a, b in list(zip(row_native, col_native))[:10]],
            last_10_native=[[float(a), float(b)] for a, b in list(zip(row_native, col_native))[-10:]],
        )
    with open(WORKDIR / "extract_line_diag.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
