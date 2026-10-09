"""Save visual crops for human inspection: Box B's F5 content vs its matched F4-pristine source location (to
confirm the paste visually), and Box C's F5 content vs the best candidates found so far, plus a self-search of
F5's own MARKED image (excluding the native box's own neighbourhood) and F4's own MARKED image, to widen the
search for C's true source."""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.signal import fftconvolve

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RETURNS = RET / "returns_v2"
OUT = RET / "code" / "forensics_crops"

reg = {e["id"]: e for e in json.loads((RETURNS / "REGISTRY_merged.json").read_text(encoding="utf-8"))}
MARKED = {"LP-F3": "PLATE_FJ_LP-F3 marked.png", "LP-F4": "PLATE_FJ_LP-F4 marked.png", "LP-F5": "PLATE_FJ_LP-F5 marked.png"}
MARGIN_LEFT, MARGIN_TOP = 170, 480
MARGIN_PX = 60


def native_to_full_image_xy(ny, nx, nb, up):
    return MARGIN_TOP + (ny - nb["y0"]) * up, MARGIN_LEFT + (nx - nb["x0"]) * up


def load(plate_id, kind):
    path = RETURNS / (MARKED[plate_id] if kind == "marked" else reg[plate_id]["file"])
    return np.array(Image.open(path).convert("RGB"))


def yellow_mask_rgb(rgb):
    r, g, b = rgb[..., 0].astype(np.float64), rgb[..., 1].astype(np.float64), rgb[..., 2].astype(np.float64)
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    v = mx / 255.0
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    delta = mx - mn
    hue = np.zeros_like(mx)
    mr = (mx == r) & (delta > 0); mg = (mx == g) & (delta > 0); mb = (mx == b) & (delta > 0)
    hue[mr] = (60 * ((g[mr] - b[mr]) / delta[mr]) + 360) % 360
    hue[mg] = (60 * ((b[mg] - r[mg]) / delta[mg]) + 120) % 360
    hue[mb] = (60 * ((r[mb] - g[mb]) / delta[mb]) + 240) % 360
    return (hue >= 40) & (hue <= 80) & (s >= 0.25) & (v >= 0.3)


def best_match(template_gray, template_valid, search_gray, exclude_rect=None):
    th, tw = template_gray.shape
    t = template_gray * template_valid
    tsq_sum = float((template_gray[template_valid] ** 2).sum())
    n_valid = float(template_valid.sum())
    mask_f = template_valid.astype(np.float64)
    local_sumsq = fftconvolve(search_gray ** 2, mask_f[::-1, ::-1], mode="valid")
    cross = fftconvolve(search_gray, t[::-1, ::-1], mode="valid")
    ssd = tsq_sum - 2 * cross + local_sumsq
    ssd_per_px = ssd / max(n_valid, 1.0)
    if exclude_rect is not None:
        ey0, ey1, ex0, ex1 = exclude_rect
        ssd_per_px = ssd_per_px.copy()
        ssd_per_px[max(0, ey0):ey1, max(0, ex0):ex1] = np.inf
    idx = np.unravel_index(np.argmin(ssd_per_px), ssd_per_px.shape)
    return int(idx[0]), int(idx[1]), float(ssd_per_px[idx])


boxes_raw = json.loads((RET / "code" / "yellow_squares_raw.json").read_text(encoding="utf-8"))
boxB = boxes_raw[2]["native_bbox"]
boxC = boxes_raw[3]["native_bbox"]

nb_f5 = reg["LP-F5"]["native_bbox"]; up5 = reg["LP-F5"]["upsample"]
nb_f4 = reg["LP-F4"]["native_bbox"]; up4 = reg["LP-F4"]["upsample"]

f5_marked_rgb = load("LP-F5", "marked")
f5_marked_gray = f5_marked_rgb.astype(np.float64).mean(axis=2)
f4_pristine_rgb = load("LP-F4", "pristine")
f4_marked_rgb = load("LP-F4", "marked")
f4_marked_gray = f4_marked_rgb.astype(np.float64).mean(axis=2)


def crop_box(nb_box, nb_plate, up, img):
    y0f, x0f = native_to_full_image_xy(nb_box["y0"], nb_box["x0"], nb_plate, up)
    y1f, x1f = native_to_full_image_xy(nb_box["y1"], nb_box["x1"], nb_plate, up)
    y0, y1 = int(y0f) - MARGIN_PX, int(y1f) + MARGIN_PX
    x0, x1 = int(x0f) - MARGIN_PX, int(x1f) + MARGIN_PX
    y0c, x0c = max(0, y0), max(0, x0)
    y1c, x1c = min(img.shape[0], y1), min(img.shape[1], x1)
    return img[y0c:y1c, x0c:x1c], (y0, y1, x0, x1)

# --- Box B visual confirmation: save F5's crop and the matched F4-pristine region side by side ---
b_crop_f5, winB = crop_box(boxB, nb_f5, up5, f5_marked_rgb)
y0, y1, x0, x1 = winB
# matched offset found earlier (F4 pristine): (497, 3468) top-left, same shape as template
th, tw = b_crop_f5.shape[:2]
match_f4_region = f4_pristine_rgb[497:497 + th, 3468:3468 + tw]
Image.fromarray(b_crop_f5).save(OUT / "FINAL_B_F5marked.png")
Image.fromarray(match_f4_region).save(OUT / "FINAL_B_F4pristine_matchedsource.png")
side = np.concatenate([b_crop_f5, np.full((th, 10, 3), 255, np.uint8), match_f4_region[:th, :tw]], axis=1)
Image.fromarray(side).save(OUT / "FINAL_B_sidebyside.png")
print("Box B: F5 crop shape", b_crop_f5.shape, "matched F4 pristine region shape", match_f4_region.shape)
# convert match top-left back to F4 native coords
match_native_y = nb_f4["y0"] + (497 - MARGIN_TOP) / up4
match_native_x = nb_f4["x0"] + (3468 - MARGIN_LEFT) / up4
print("Box B F4-pristine match top-left in NATIVE coords:", match_native_y, match_native_x,
      " (box B's own native top-left was:", boxB["y0"] - 60/up5, boxB["x0"] - 60/up5, ")")

# --- Box C: widen the search -- self-search within F5's own MARKED image (excluding native neighbourhood),
# and F4's own MARKED image (not just pristine) ---
c_crop_f5, winC = crop_box(boxC, nb_f5, up5, f5_marked_rgb)
cy0, cy1, cx0, cx1 = winC
c_gray = f5_marked_gray[cy0:cy1, cx0:cx1]
ym = yellow_mask_rgb(c_crop_f5)
valid = ~ym
Image.fromarray(c_crop_f5).save(OUT / "FINAL_C_F5marked.png")

# self-search within F5 marked, excluding a generous box around its own native location
m_self = best_match(c_gray, valid, f5_marked_gray, exclude_rect=(cy0 - 200, cy1 + 200, cx0 - 200, cx1 + 200))
print("Box C best match in F5's OWN MARKED image (excluding its own neighbourhood):", m_self)
th2, tw2 = c_gray.shape
region_self = f5_marked_rgb[m_self[0]:m_self[0] + th2, m_self[1]:m_self[1] + tw2]
Image.fromarray(region_self).save(OUT / "FINAL_C_F5marked_selfmatch.png")

m_f4m = best_match(c_gray, valid, f4_marked_gray)
print("Box C best match in F4's OWN MARKED image:", m_f4m)
region_f4m = f4_marked_rgb[m_f4m[0]:m_f4m[0] + th2, m_f4m[1]:m_f4m[1] + tw2]
Image.fromarray(region_f4m).save(OUT / "FINAL_C_F4marked_match.png")
