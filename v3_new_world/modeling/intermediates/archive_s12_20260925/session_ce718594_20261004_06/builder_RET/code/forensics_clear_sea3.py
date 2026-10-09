"""Full template-match search: for each box's marked-image patch (yellow ink blanked to local mean), find the
best-matching location (lowest SSD, via FFT cross-correlation) within candidate PRISTINE search images (its own
plate, and neighbouring overlap plates). A genuine mark's best match is at its OWN location with near-zero SSD.
A pasted patch's best match is at some OTHER location (the true source), with a much lower SSD there than at its
own (destination) location.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.signal import fftconvolve

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RETURNS = RET / "returns_v2"
OUT = RET / "code" / "forensics_crops"

reg = {e["id"]: e for e in json.loads((RETURNS / "REGISTRY_merged.json").read_text(encoding="utf-8"))}
MARKED = {"LP-F2": "PLATE_FJ_LP-F2 marked.png", "LP-F3": "PLATE_FJ_LP-F3 marked.png",
          "LP-F4": "PLATE_FJ_LP-F4 marked.png", "LP-F5": "PLATE_FJ_LP-F5 marked.png"}
MARGIN_LEFT, MARGIN_TOP = 170, 480
MARGIN_PX = 60


def native_to_full_image_xy(ny, nx, nb, up):
    return MARGIN_TOP + (ny - nb["y0"]) * up, MARGIN_LEFT + (nx - nb["x0"]) * up


def load_gray(plate_id, kind):
    path = RETURNS / (MARKED[plate_id] if kind == "marked" else reg[plate_id]["file"])
    rgb = np.array(Image.open(path).convert("RGB")).astype(np.float64)
    return rgb, rgb.mean(axis=2)


def yellow_mask_rgb(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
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


def best_match(template_gray, template_valid, search_gray):
    """Returns (best_y, best_x, best_ssd_per_px, ssd_map) for template matched against search (valid mask marks
    pixels to include in the SSD, e.g. excluding blanked ink pixels)."""
    th, tw = template_gray.shape
    sh, sw = search_gray.shape
    if sh < th or sw < tw:
        return None
    t = template_gray * template_valid
    tsq_sum = float((template_gray[template_valid] ** 2).sum())
    n_valid = float(template_valid.sum())
    # local sum of search^2 over template-sized window, weighted by valid mask footprint via convolution with mask
    mask_f = template_valid.astype(np.float64)
    search_sq = search_gray ** 2
    local_sumsq = fftconvolve(search_sq, mask_f[::-1, ::-1], mode="valid")
    cross = fftconvolve(search_gray, t[::-1, ::-1], mode="valid")
    ssd = tsq_sum - 2 * cross + local_sumsq
    ssd_per_px = ssd / max(n_valid, 1.0)
    idx = np.unravel_index(np.argmin(ssd_per_px), ssd_per_px.shape)
    return int(idx[0]), int(idx[1]), float(ssd_per_px[idx]), ssd_per_px


def analyze(name, plate_id, nb_box, search_plates):
    nb_plate = reg[plate_id]["native_bbox"]
    up = reg[plate_id]["upsample"]
    marked_rgb, marked_gray = load_gray(plate_id, "marked")
    y0f, x0f = native_to_full_image_xy(nb_box["y0"], nb_box["x0"], nb_plate, up)
    y1f, x1f = native_to_full_image_xy(nb_box["y1"], nb_box["x1"], nb_plate, up)
    y0, y1 = int(y0f) - MARGIN_PX, int(y1f) + MARGIN_PX
    x0, x1 = int(x0f) - MARGIN_PX, int(x1f) + MARGIN_PX
    y0, x0 = max(0, y0), max(0, x0)
    y1, x1 = min(marked_rgb.shape[0], y1), min(marked_rgb.shape[1], x1)
    tmpl_rgb = marked_rgb[y0:y1, x0:x1]
    tmpl_gray = marked_gray[y0:y1, x0:x1]
    ym = yellow_mask_rgb(tmpl_rgb)
    valid = ~ym
    own_pristine_rgb, own_pristine_gray = load_gray(plate_id, "pristine")
    own_idx = best_match(tmpl_gray, valid, own_pristine_gray)
    own_ssd_at_native = None
    # SSD at the box's own (correct) native location within its own pristine:
    sub = own_pristine_gray[y0:y1, x0:x1]
    if sub.shape == tmpl_gray.shape:
        d = (tmpl_gray[valid] - sub[valid]) ** 2
        own_ssd_at_native = float(d.mean())
    print(f"=== {name} (plate {plate_id}, native box {nb_box}) ===")
    print(f"  template shape={tmpl_gray.shape}, valid_px={int(valid.sum())}")
    print(f"  SSD/px AT OWN NATIVE LOCATION (own pristine): {own_ssd_at_native}")
    print(f"  BEST MATCH searching own pristine (full image): offset=({own_idx[0]},{own_idx[1]}) ssd/px={own_idx[2]:.2f}"
          f"  [delta from native-loc top-left ({y0},{x0})]")
    results = dict(own_native_ssd=own_ssd_at_native, own_best=dict(y=own_idx[0], x=own_idx[1], ssd=own_idx[2],
                                                                    native_topleft=(y0, x0)))
    for sp in search_plates:
        if sp == plate_id:
            continue
        _, sp_gray = load_gray(sp, "pristine")
        m = best_match(tmpl_gray, valid, sp_gray)
        if m is None:
            continue
        print(f"  BEST MATCH searching {sp} pristine (full image): offset=({m[0]},{m[1]}) ssd/px={m[2]:.2f}")
        results[f"best_in_{sp}"] = dict(y=m[0], x=m[1], ssd=m[2])
    return results


boxes_raw = json.loads((RET / "code" / "yellow_squares_raw.json").read_text(encoding="utf-8"))
boxA = boxes_raw[0]["native_bbox"]
boxB_f5 = boxes_raw[2]["native_bbox"]
boxC = boxes_raw[3]["native_bbox"]

all_results = {}
all_results["A_on_F2"] = analyze("A_on_F2", "LP-F2", boxA, search_plates=["LP-F1", "LP-F3"])
all_results["B_on_F5"] = analyze("B_on_F5", "LP-F5", boxB_f5, search_plates=["LP-F4", "LP-F3"])
all_results["C_on_F5"] = analyze("C_on_F5", "LP-F5", boxC, search_plates=["LP-F4", "LP-F3"])

(RET / "code" / "forensics_results2.json").write_text(json.dumps(all_results, indent=1), encoding="utf-8")
