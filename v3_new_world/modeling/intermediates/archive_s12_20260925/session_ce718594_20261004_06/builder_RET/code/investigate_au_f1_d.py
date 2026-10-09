"""AU-F1 investigation part 4: tighten the component-aware measure (p75 half-width + slack, matching the fact
that a curving stroke's OUTER edge sits farther from the centreline than a straight segment's -- p75 is a better
single representative than the median for that reason) and inspect whether the weakest components (red #2, #4)
have a real dropped branch or just curvature/end-cap rim pixels."""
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
red_mask_full = diff & (sat >= sat_min) & np.any([(hue >= lo) & (hue <= hi) for lo, hi in ((340.0, 360.0), (0.0, 8.0))], axis=0)
red_p = red_mask_full[y0:y0 + h, x0:x0 + w]
closed = ndimage.binary_closing(red_p, structure=np.ones((3, 3), bool), iterations=2)
lab, n = ndimage.label(closed, structure=np.ones((3, 3), bool))
dist_in = ndimage.distance_transform_edt(closed)

total_ink = 0; total_covered = 0
uncov = np.zeros_like(red_p)
for c in res["red"]["components"]:
    cid = c["component_id"]
    comp_mask = (lab == cid)
    n_ink = int(comp_mask.sum())
    hw_p75 = float(np.percentile(dist_in[comp_mask], 75))
    threshold = max(float(px_per_cell), hw_p75) + 1.0
    pts = [ES._polyline_dense_points(c["main_poly"])] + [ES._polyline_dense_points(b["poly"]) for b in c["branches"]]
    pts = np.concatenate([p for p in pts if len(p)], axis=0)
    tree = cKDTree(pts)
    ys_c, xs_c = np.nonzero(comp_mask)
    d, _ = tree.query(np.stack([ys_c, xs_c], axis=1), k=1)
    covered = d <= threshold
    total_ink += n_ink; total_covered += int(covered.sum())
    uncov[ys_c[~covered], xs_c[~covered]] = True
    if cid in (2, 4):
        print(f"comp {cid}: n_ink={n_ink} hw_p75={hw_p75:.2f} threshold={threshold:.2f} coverage={covered.mean():.4f}")

print("RED p75+1.0 coverage: %.4f (%d/%d)" % (total_covered / total_ink, total_covered, total_ink))

qa = np.array(Image.open(RETURNS / "PLATE_FJ_AU-F1-marked.png").convert("RGB"))[y0:y0 + h, x0:x0 + w].copy()
qa[uncov] = [0, 255, 0]
Image.fromarray(qa).resize((w * 3, h * 3), Image.NEAREST).save(str(RET / "code" / "AU-F1_red_p75_QA_3x.png"))

# zoom crops on components 2 and 4 bboxes (upscaled) for a by-eye check
slices = ndimage.find_objects(lab)
for cid in (2, 4):
    sl = slices[cid - 1]
    pad = 6
    y0s = max(sl[0].start - pad, 0); y1s = min(sl[0].stop + pad, h)
    x0s = max(sl[1].start - pad, 0); x1s = min(sl[1].stop + pad, w)
    crop = qa[y0s:y1s, x0s:x1s]
    Image.fromarray(crop).resize(((x1s - x0s) * 6, (y1s - y0s) * 6), Image.NEAREST).save(
        str(RET / "code" / f"AU-F1_red_comp{cid}_zoom.png"))
    print(f"saved zoom for comp {cid}: bbox y{y0s}-{y1s} x{x0s}-{x1s}")
