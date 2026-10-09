"""AU-F1 investigation part 3: the per-pixel local half-width measure fails at junctions/endpoints (an ink blob's
EDGE pixels have small local distance-to-boundary even though the blob's true radius, measured from its own
skeleton point, is larger -- confirmed visually: part-2's QA image shows 'uncovered' clusters sitting exactly at
every junction and stroke end-cap, not mid-stroke). Fix: use a PER-COMPONENT representative half-width (median,
away from the junction/endpoint outliers that inflate it) as a uniform threshold for that component's own ink,
combined with the floor of 1 native cell, per the brief's 'max(1 native cell, the stroke's own half-width)'.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import extract_strokes as ES

RETURNS = RET / "returns_v1"
reg = json.loads((RETURNS / "REGISTRY.json").read_text(encoding="utf-8"))
entry = next(e for e in reg if e["id"] == "AU-F1")
nb = entry["native_bbox"]; up = entry["upsample"]
panel_bbox = dict(x0=170, y0=480, w=int(round(nb["w"] * up)), h=int(round(nb["h"] * up)))
px_per_cell = up

res = ES.extract_strokes(
    painted_plate_path=str(RETURNS / "PLATE_FJ_AU-F1-marked.png"),
    pristine_plate_path=str(RETURNS / "PLATE_FJ_AU-F1.png"),
    panel_bbox=panel_bbox,
    expected_pristine_sha256=entry["sha256"],
)

mine = np.array(Image.open(RETURNS / "PLATE_FJ_AU-F1.png").convert("RGB"))
auth_rgb = np.array(Image.open(RETURNS / "PLATE_FJ_AU-F1-marked.png").convert("RGB"))
diff = np.any(mine != auth_rgb, axis=2)
hue, sat, val = ES.rgb_to_hsv_np(auth_rgb.astype(np.float64))
sat_min = 0.30
x0, y0, w, h = panel_bbox["x0"], panel_bbox["y0"], panel_bbox["w"], panel_bbox["h"]


def component_aware_coverage(colour, hue_ranges, close_iters, components):
    if colour == "red":
        mask_full = diff & (sat >= sat_min) & np.any([(hue >= lo) & (hue <= hi) for lo, hi in hue_ranges], axis=0)
    else:
        mask_full = diff & (sat >= sat_min) & (hue > hue_ranges[0]) & (hue <= hue_ranges[1])
    mask_p = mask_full[y0:y0 + h, x0:x0 + w]
    closed = ndimage.binary_closing(mask_p, structure=np.ones((3, 3), bool), iterations=close_iters)
    lab, n = ndimage.label(closed, structure=np.ones((3, 3), bool))
    dist_in = ndimage.distance_transform_edt(closed)

    total_ink = 0
    total_covered = 0
    uncovered_mask = np.zeros_like(mask_p)
    per_comp_report = []
    for c in components:
        cid = c["component_id"]
        comp_mask = (lab == cid)
        n_ink = int(comp_mask.sum())
        if n_ink == 0:
            continue
        hw_vals = dist_in[comp_mask]
        hw_median = float(np.median(hw_vals))
        hw_p75 = float(np.percentile(hw_vals, 75))
        threshold = max(float(px_per_cell), hw_median)
        pts = [ES._polyline_dense_points(c["main_poly"])]
        for b in c["branches"]:
            pts.append(ES._polyline_dense_points(b["poly"]))
        pts = np.concatenate([p for p in pts if len(p)], axis=0)
        tree = cKDTree(pts)
        ys_c, xs_c = np.nonzero(comp_mask)
        d, _ = tree.query(np.stack([ys_c, xs_c], axis=1), k=1)
        covered = d <= (threshold + 1.0)  # +1px slack: skeleton is a 1px medial-axis approx of a >=1px-thick stroke
        total_ink += n_ink
        total_covered += int(covered.sum())
        uncovered_mask[ys_c[~covered], xs_c[~covered]] = True
        per_comp_report.append(dict(component_id=cid, n_ink=n_ink, hw_median=round(hw_median, 2),
                                     hw_p75=round(hw_p75, 2), threshold_px=round(threshold, 2),
                                     coverage=round(float(covered.mean()), 4)))
    share = total_covered / total_ink if total_ink else None
    return dict(share=share, total_ink=total_ink, total_covered=total_covered,
                uncovered_mask=uncovered_mask, per_component=per_comp_report)


red_res = component_aware_coverage("red", ((340.0, 360.0), (0.0, 8.0)), 2, res["red"]["components"])
orange_res = component_aware_coverage("orange", (8.0, 44.0), 3, res["orange"]["components"])

print("RED component-aware coverage: %.4f (%d/%d px)" % (red_res["share"], red_res["total_covered"], red_res["total_ink"]))
for r in red_res["per_component"]:
    print("  ", r)
print()
print("ORANGE component-aware coverage: %.4f (%d/%d px)" % (orange_res["share"], orange_res["total_covered"], orange_res["total_ink"]))
for r in orange_res["per_component"]:
    print("  ", r)

# QA visualization combining both colours' uncovered pixels
qa = np.array(Image.open(RETURNS / "PLATE_FJ_AU-F1-marked.png").convert("RGB"))[y0:y0 + h, x0:x0 + w].copy()
qa[red_res["uncovered_mask"]] = [0, 255, 0]
qa[orange_res["uncovered_mask"]] = [0, 200, 255]
Image.fromarray(qa).resize((w * 3, h * 3), Image.NEAREST).save(str(RET / "code" / "AU-F1_uncovered_componentaware_QA_3x.png"))
print("saved QA image (green=red-uncovered, cyan=orange-uncovered)")

# cluster sizes of remaining uncovered (native cells, not just px)
for name, m in (("red", red_res["uncovered_mask"]), ("orange", orange_res["uncovered_mask"])):
    lab, n = ndimage.label(m, structure=np.ones((3, 3), bool))
    sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1)) if n else np.array([])
    print(name, "remaining uncovered clusters:", n, "sizes>5px:", sorted([s for s in sizes.tolist() if s > 5], reverse=True))

out = dict(red_share=red_res["share"], red_total_ink=red_res["total_ink"],
           orange_share=orange_res["share"], orange_total_ink=orange_res["total_ink"],
           red_per_component=red_res["per_component"], orange_per_component=orange_res["per_component"])
(RET / "code" / "AU-F1_coverage_componentaware.json").write_text(json.dumps(out, indent=1))
