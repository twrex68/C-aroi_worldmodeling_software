"""Validate plate_geom.PlateGeom against ground truth: the predecessor's draft plate PNG contains a red fitted
line drawn at EXACTLY KNOWN native coordinates (col_native = a*row_native + b, from run_report.json's
crest_line_fit). For many sampled image rows, detect where the red line actually sits (pixel column) in the
draft PNG, predict where PlateGeom says it should sit, and report the deviation in pixels. This proves the
inverse transform used to read the author's yellow line off the corrected plate is correct to within
display-pixel precision, using a fully independent check (ground-truth native formula vs. rendered pixels)."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

from plate_geom import PlateGeom

PRED = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_CID")
WORKDIR = Path(__file__).resolve().parent

SHEETS = {
    "lp": dict(H=7572, W=8192, draft=PRED / "lp_continent_split_plate.png"),
    "arisca_ulthwain": dict(H=4722, W=8192, draft=PRED / "arisca_ulthwain_continent_split_plate.png"),
}


def load_rgb(path):
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8)


def is_red(rgb):
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    # bright "#d61f1f" (214,31,31) or dark "#8a0e0e" (138,14,14): red channel dominant, g and b both low and close
    return (r > 100) & (r > g + 40) & (r > b + 40) & (g < 80) & (b < 80)


def main():
    report = json.loads((PRED / "run_report.json").read_text(encoding="utf-8"))
    out = {}
    for slug, info in SHEETS.items():
        H, W = info["H"], info["W"]
        fit = report["sheets"][slug]["crest_line_fit"]
        a, b = fit["a"], fit["b"]
        pg = PlateGeom(H, W)
        canvas_ok = (pg.canvas_w_px, pg.canvas_h_px) == tuple(Image.open(info["draft"]).size)
        # main-axes pixel bbox (image/row-col convention), to exclude the locator inset / legend-icon / title
        # areas, which also contain red-coloured pixels unrelated to the fitted crest line
        bbox_disp = pg.ax.get_window_extent()
        ax_top_row, ax_left_col = pg._disp_to_img(bbox_disp.x0, bbox_disp.y1)
        ax_bot_row, ax_right_col = pg._disp_to_img(bbox_disp.x1, bbox_disp.y0)
        img = load_rgb(info["draft"])
        red_mask = is_red(img)
        red_mask[:int(np.floor(ax_top_row)) + 1, :] = False
        red_mask[int(np.ceil(ax_bot_row)):, :] = False
        red_mask[:, :int(np.floor(ax_left_col)) + 1] = False
        red_mask[:, int(np.ceil(ax_right_col)):] = False
        red_rows = np.unique(np.where(red_mask)[0])
        deviations = []
        samples = []
        for img_row in red_rows:
            cols = np.where(red_mask[img_row])[0]
            if len(cols) == 0:
                continue
            actual_col = float(cols.mean())
            row_native, _ = pg.pixel_to_native(float(img_row), actual_col)
            col_native_pred = a * row_native + b
            if not (0 <= col_native_pred <= W - 1):
                continue
            _, pred_col_px = pg.native_to_pixel(row_native, col_native_pred)
            dev = abs(pred_col_px - actual_col)
            deviations.append(dev)
            if len(samples) < 5 or img_row % 200 == 0:
                samples.append(dict(img_row=int(img_row), actual_col_px=actual_col,
                                     row_native=row_native, pred_col_px=pred_col_px, dev_px=dev))
        deviations = np.array(deviations)
        out[slug] = dict(
            canvas_px=[pg.canvas_w_px, pg.canvas_h_px],
            draft_png_size=list(Image.open(info["draft"]).size),
            canvas_matches_png=bool(canvas_ok),
            axes_bbox_img_rc=[float(ax_top_row), float(ax_left_col), float(ax_bot_row), float(ax_right_col)],
            f=pg.f, Hd=pg.Hd, Wd=pg.Wd,
            n_red_rows_checked=int(len(deviations)),
            dev_px_mean=float(deviations.mean()) if len(deviations) else None,
            dev_px_max=float(deviations.max()) if len(deviations) else None,
            dev_px_p95=float(np.percentile(deviations, 95)) if len(deviations) else None,
            samples=samples[:10],
        )
        pg.close()
    with open(WORKDIR / "transform_validation.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
