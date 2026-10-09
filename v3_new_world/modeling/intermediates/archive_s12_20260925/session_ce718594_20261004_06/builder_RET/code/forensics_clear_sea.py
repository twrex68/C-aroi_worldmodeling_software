"""R135-3 follow-up: forensic identification of which of the 3 detected yellow clear-sea boxes is a copy-paste
residue (the author drew TWO real sections; one box is a side-effect of copying a section from one LP plate to
another to line up fjords at the F4/F5 crossover -- the same operation that produced the already-flagged
ghost-duplicate margin fragments on LP-F3/F4/F5).

Method: for each box, crop a generous patch (core box + margin) from the MARKED image at its own native location,
mask out the yellow ink itself, and compare the remaining TERRAIN pixels against the PRISTINE image at that same
native location. A genuinely hand-marked box sits on its own correct terrain (marked-vs-pristine terrain diff is
near zero, only the ink differs). A pasted box carries its SOURCE location's terrain, which will NOT match the
pristine terrain at the destination -- and a search should find a shifted location elsewhere that DOES match
(the true source of the paste).
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RETURNS = RET / "returns_v2"
OUT = RET / "code" / "forensics_crops"
OUT.mkdir(exist_ok=True)

reg = {e["id"]: e for e in json.loads((RETURNS / "REGISTRY_merged.json").read_text(encoding="utf-8"))}

MARKED = {
    "LP-F2": "PLATE_FJ_LP-F2 marked.png", "LP-F4": "PLATE_FJ_LP-F4 marked.png", "LP-F5": "PLATE_FJ_LP-F5 marked.png",
}
PRISTINE = {"LP-F2": "LP-F2", "LP-F4": "LP-F4", "LP-F5": "LP-F5"}

MARGIN_LEFT, MARGIN_TOP = 170, 480
MARGIN_PX = 60  # extra context around each box, in panel pixels


def native_to_full_image_xy(ny, nx, nb, up):
    py = (ny - nb["y0"]) * up
    px = (nx - nb["x0"]) * up
    return MARGIN_TOP + py, MARGIN_LEFT + px  # full-image (row, col)


def load(plate_id, kind):
    path = RETURNS / (MARKED[plate_id] if kind == "marked" else reg[plate_id]["file"])
    return np.array(Image.open(path).convert("RGB"))


def crop_native_bbox(img, nb_box, nb_plate, up, margin=MARGIN_PX):
    y0f, x0f = native_to_full_image_xy(nb_box["y0"], nb_box["x0"], nb_plate, up)
    y1f, x1f = native_to_full_image_xy(nb_box["y1"], nb_box["x1"], nb_plate, up)
    y0, y1 = int(y0f) - margin, int(y1f) + margin
    x0, x1 = int(x0f) - margin, int(x1f) + margin
    y0 = max(0, y0); x0 = max(0, x0)
    y1 = min(img.shape[0], y1); x1 = min(img.shape[1], x1)
    return img[y0:y1, x0:x1], (y0, y1, x0, x1)


def yellow_mask(rgb):
    r, g, b = rgb[..., 0].astype(np.float64), rgb[..., 1].astype(np.float64), rgb[..., 2].astype(np.float64)
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    v = mx / 255.0
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    delta = mx - mn
    hue = np.zeros_like(mx)
    mask_r = (mx == r) & (delta > 0)
    mask_g = (mx == g) & (delta > 0)
    mask_b = (mx == b) & (delta > 0)
    hue[mask_r] = (60 * ((g[mask_r] - b[mask_r]) / delta[mask_r]) + 360) % 360
    hue[mask_g] = (60 * ((b[mask_g] - r[mask_g]) / delta[mask_g]) + 120) % 360
    hue[mask_b] = (60 * ((r[mask_b] - g[mask_b]) / delta[mask_b]) + 240) % 360
    return (hue >= 40) & (hue <= 80) & (s >= 0.25) & (v >= 0.3)


boxes_raw = json.loads((RET / "code" / "yellow_squares_raw.json").read_text(encoding="utf-8"))
boxA = boxes_raw[0]  # LP-F2
boxB_f4 = boxes_raw[1]  # LP-F4
boxB_f5 = boxes_raw[2]  # LP-F5 (near-dup of boxB_f4)
boxC = boxes_raw[3]  # LP-F5 second

cases = [
    ("A_on_F2", "LP-F2", boxA["native_bbox"]),
    ("B_on_F4", "LP-F4", boxB_f4["native_bbox"]),
    ("B_on_F5", "LP-F5", boxB_f5["native_bbox"]),
    ("C_on_F5", "LP-F5", boxC["native_bbox"]),
]

results = {}
for name, plate_id, nb_box in cases:
    nb_plate = reg[plate_id]["native_bbox"]
    up = reg[plate_id]["upsample"]
    marked_img = load(plate_id, "marked")
    pristine_img = load(plate_id, "pristine")
    m_crop, win = crop_native_bbox(marked_img, nb_box, nb_plate, up)
    p_crop, win2 = crop_native_bbox(pristine_img, nb_box, nb_plate, up)
    assert win == win2
    ym = yellow_mask(m_crop)
    diff = np.abs(m_crop.astype(np.int16) - p_crop.astype(np.int16)).sum(axis=2)
    non_yellow = ~ym
    terrain_diff_mean = float(diff[non_yellow].mean())
    terrain_diff_p90 = float(np.percentile(diff[non_yellow], 90))
    frac_terrain_changed = float((diff[non_yellow] > 20).mean())
    Image.fromarray(m_crop).save(OUT / f"{name}_marked.png")
    Image.fromarray(p_crop).save(OUT / f"{name}_pristine.png")
    diffimg = np.clip(diff, 0, 255).astype(np.uint8)
    Image.fromarray(diffimg).save(OUT / f"{name}_diff.png")
    results[name] = dict(window=win, yellow_px=int(ym.sum()), crop_shape=list(m_crop.shape),
                          terrain_diff_mean=round(terrain_diff_mean, 2), terrain_diff_p90=round(terrain_diff_p90, 2),
                          frac_terrain_changed=round(frac_terrain_changed, 4))
    print(name, results[name])

(RET / "code" / "forensics_results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
