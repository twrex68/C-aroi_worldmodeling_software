"""builder_RET -- AU-F1 coverage investigation (first task per the brief's KNOWN CAVEAT).

Panel bbox derivation: make_marking_plates.py (read-only, not reused code) places the single terrain panel at
PANEL_X=MARGIN_LEFT=170, PANEL_Y=MARGIN_TOP=480 on every plate (both constants are canvas-content-independent --
MARGIN_TOP/LEFT are fixed, only MARGIN_BOT varies with caption length, and that's below the panel). Panel pixel
size = round(native_w*upsample) x round(native_h*upsample), which is exactly REGISTRY image_size minus the margins.
This is the NEW single-panel layout (R133), not the old before/after smoke-test layout in extract_strokes.py's
__main__ block -- that one is explicitly not reused per the brief.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import extract_strokes as ES

MARGIN_LEFT, MARGIN_TOP = 170, 480

RETURNS = RET / "returns_v1"
reg = json.loads((RETURNS / "REGISTRY.json").read_text(encoding="utf-8"))
entry = next(e for e in reg if e["id"] == "AU-F1")
nb = entry["native_bbox"]
up = entry["upsample"]
panel_w = int(round(nb["w"] * up))
panel_h = int(round(nb["h"] * up))
panel_bbox = dict(x0=MARGIN_LEFT, y0=MARGIN_TOP, w=panel_w, h=panel_h)
print("panel_bbox:", panel_bbox, "expected image_size:", entry["image_size"])

painted = RETURNS / "PLATE_FJ_AU-F1-marked.png"
pristine = RETURNS / "PLATE_FJ_AU-F1.png"

res = ES.extract_strokes(
    painted_plate_path=str(painted),
    pristine_plate_path=str(pristine),
    panel_bbox=panel_bbox,
    expected_pristine_sha256=entry["sha256"],
)
print("registration:", res["registration"])
print("RED: n_components", res["red"]["n_components"], "n_branches", res["red"]["n_branches"],
      "coverage", res["red"]["coverage"]["share_within_1px"], res["red"]["coverage"]["share_within_3px"],
      "n_drawn_px", res["red"]["coverage"]["n_drawn_px"])
print("ORANGE: n_components", res["orange"]["n_components"], "n_branches", res["orange"]["n_branches"],
      "coverage", res["orange"]["coverage"]["share_within_1px"], res["orange"]["coverage"]["share_within_3px"],
      "n_drawn_px", res["orange"]["coverage"]["n_drawn_px"])

# ---- stroke-width investigation ----
# Re-derive the red/orange masks exactly as extract_strokes does internally, then look at the distance-transform
# width of the drawn ink itself (distance from each ink pixel to the ink boundary -- doubled gives local stroke
# width), compared against the component-level coverage distances.
mine = np.array(Image.open(pristine).convert("RGB"))
auth_rgb = np.array(Image.open(painted).convert("RGB"))
diff = np.any(mine != auth_rgb, axis=2)
hue, sat, val = ES.rgb_to_hsv_np(auth_rgb.astype(np.float64))
red_hue_ranges = ((340.0, 360.0), (0.0, 8.0))
sat_min = 0.30
red_mask_full = diff & (sat >= sat_min) & np.any([(hue >= lo) & (hue <= hi) for lo, hi in red_hue_ranges], axis=0)
x0, y0, w, h = panel_bbox["x0"], panel_bbox["y0"], panel_bbox["w"], panel_bbox["h"]
red_p = red_mask_full[y0:y0 + h, x0:x0 + w]
print("red ink px (panel-local, pre-closing):", int(red_p.sum()))

# distance transform INSIDE the ink mask -> half-width at each ink pixel; take the closing-stage mask the
# extractor actually used (close_iters_red=2) for an apples-to-apples width estimate
closed = ndimage.binary_closing(red_p, structure=np.ones((3, 3), bool), iterations=2)
dist_in = ndimage.distance_transform_edt(closed)
half_widths = dist_in[closed]
print("red stroke half-width stats (px): mean=%.2f median=%.2f p90=%.2f max=%.2f" % (
    half_widths.mean(), np.median(half_widths), np.percentile(half_widths, 90), half_widths.max()))

# Now recompute coverage using a PER-PIXEL threshold = that pixel's own local half-width (dilated-centreline
# measure) instead of the extractor's fixed 1/3 px thresholds, using the same centreline points already extracted.
comp = res["red"]["components"]
all_pts = []
for c in comp:
    all_pts.append(ES._polyline_dense_points(c["main_poly"]))
    for b in c["branches"]:
        all_pts.append(ES._polyline_dense_points(b["poly"]))
pts = np.concatenate([p for p in all_pts if len(p)], axis=0) if all_pts else np.zeros((0, 2))
from scipy.spatial import cKDTree
tree = cKDTree(pts)
ys_d, xs_d = np.nonzero(red_p)
d, _ = tree.query(np.stack([ys_d, xs_d], axis=1), k=1)
local_hw = dist_in[ys_d, xs_d]
# the dilated-centreline measure: covered if distance-to-centreline <= this pixel's local half-width (+0.5 px
# slack for the skeleton being a 1-px-wide approximation of the stroke's true medial axis)
covered_hw = d <= (local_hw + 0.5)
print("red coverage by half-width-dilated centreline: %.4f (n=%d)" % (covered_hw.mean(), len(ys_d)))
print("  vs fixed-1px: %.4f  fixed-3px: %.4f" % ((d <= 1.0).mean(), (d <= 3.0).mean()))

uncovered = np.zeros_like(red_p)
uncovered[ys_d[~covered_hw], xs_d[~covered_hw]] = True
print("uncovered-by-halfwidth px:", int(uncovered.sum()))
lab, n = ndimage.label(uncovered, structure=np.ones((3, 3), bool))
sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1)) if n else np.array([])
print("uncovered clusters:", n, "sizes:", sorted(sizes.tolist(), reverse=True)[:20])

# save a QA visualization
qa = np.array(Image.open(painted).convert("RGB"))[y0:y0 + h, x0:x0 + w].copy()
qa[uncovered] = [0, 255, 0]
Image.fromarray(qa).save(str(RET / "code" / "AU-F1_uncovered_halfwidth_QA.png"))
print("saved QA image.")

out = dict(
    panel_bbox=panel_bbox,
    red_n_components=res["red"]["n_components"], red_n_branches=res["red"]["n_branches"],
    red_coverage_fixed1=res["red"]["coverage"]["share_within_1px"],
    red_coverage_fixed3=res["red"]["coverage"]["share_within_3px"],
    red_n_drawn_px=res["red"]["coverage"]["n_drawn_px"],
    red_half_width_mean=float(half_widths.mean()), red_half_width_median=float(np.median(half_widths)),
    red_half_width_p90=float(np.percentile(half_widths, 90)), red_half_width_max=float(half_widths.max()),
    red_coverage_halfwidth=float(covered_hw.mean()),
    orange_n_components=res["orange"]["n_components"], orange_n_branches=res["orange"]["n_branches"],
    orange_coverage_fixed1=res["orange"]["coverage"]["share_within_1px"],
    orange_coverage_fixed3=res["orange"]["coverage"]["share_within_3px"],
    orange_n_drawn_px=res["orange"]["coverage"]["n_drawn_px"],
    uncovered_halfwidth_px=int(uncovered.sum()), uncovered_halfwidth_clusters=int(n),
)
(RET / "code" / "AU-F1_coverage_investigation.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
