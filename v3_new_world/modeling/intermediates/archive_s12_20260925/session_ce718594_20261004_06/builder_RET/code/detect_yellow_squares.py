"""R135-3: detect the author's yellow clear-sea squares on LP-F2/F4/F5. Yellow hue band [PROPOSED 44-75 deg,
sat>=0.35] -- just above orange's upper bound (44) so it doesn't collide with the branch colour. For each
connected yellow component, record its native-cell bounding box (the rectangle the author drew, whether outline or
filled -- either way the ENCLOSED area is what the author means by 'this section'); merged across the LP-F4/F5
overlap zone (cols -- actually LP segments split along columns, so check the x-overlap range) since the author
said TWO sections and F4/F5 both show yellow near the seam.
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

RETURNS = RET / "returns_v2"
OUT = RET / "code"

MARKED_FILES = {
    "LP-F2": "PLATE_FJ_LP-F2 marked.png", "LP-F3": "PLATE_FJ_LP-F3 marked.png",
    "LP-F4": "PLATE_FJ_LP-F4 marked.png", "LP-F5": "PLATE_FJ_LP-F5 marked.png",
}
YELLOW_HUE = (44.0, 75.0)
SAT_MIN = 0.35
MARGIN_LEFT, MARGIN_TOP = 170, 480


def find_yellow(pid, nb, up):
    painted = RETURNS / MARKED_FILES[pid]
    pristine = RETURNS / (pid + ".png") if pid != "LP-F2" else RETURNS / "PLATE_FJ_LP-F2.png"
    pristine = RETURNS / f"PLATE_FJ_{pid}.png"
    mine = np.array(Image.open(pristine).convert("RGB"))
    auth = np.array(Image.open(painted).convert("RGB"))
    diff = np.any(mine != auth, axis=2)
    hue, sat, val = ES.rgb_to_hsv_np(auth.astype(np.float64))
    yellow = diff & (sat >= SAT_MIN) & (hue >= YELLOW_HUE[0]) & (hue <= YELLOW_HUE[1])
    panel_w = int(round(nb["w"] * up)); panel_h = int(round(nb["h"] * up))
    x0, y0 = MARGIN_LEFT, MARGIN_TOP
    yellow_p = yellow[y0:y0 + panel_h, x0:x0 + panel_w]
    n = int(yellow_p.sum())
    print(pid, "yellow px (panel-local):", n)
    if n == 0:
        return []
    lab, nlab = ndimage.label(ndimage.binary_closing(yellow_p, structure=np.ones((5, 5), bool), iterations=2),
                               structure=np.ones((3, 3), bool))
    out = []
    for i in range(1, nlab + 1):
        ys, xs = np.nonzero(lab == i)
        if len(ys) < 10:
            continue
        # panel-local bbox -> native
        py0, py1, px0, px1 = ys.min(), ys.max(), xs.min(), xs.max()
        fill_frac = len(ys) / max((py1 - py0 + 1) * (px1 - px0 + 1), 1)
        ny0 = nb["y0"] + py0 / up; ny1 = nb["y0"] + py1 / up
        nx0 = nb["x0"] + px0 / up; nx1 = nb["x0"] + px1 / up
        out.append(dict(plate=pid, component_id=i, n_px=int(len(ys)), fill_frac=round(float(fill_frac), 3),
                         panel_bbox=dict(y0=int(py0), y1=int(py1), x0=int(px0), x1=int(px1)),
                         native_bbox=dict(y0=round(ny0, 1), y1=round(ny1, 1), x0=round(nx0, 1), x1=round(nx1, 1))))
    return out


def main():
    reg = json.loads((RETURNS / "REGISTRY_merged.json").read_text(encoding="utf-8"))
    reg_by_id = {e["id"]: e for e in reg}
    all_boxes = []
    for pid in ("LP-F2", "LP-F3", "LP-F4", "LP-F5"):
        e = reg_by_id[pid]
        boxes = find_yellow(pid, e["native_bbox"], e["upsample"])
        all_boxes.extend(boxes)
    print(json.dumps(all_boxes, indent=1))
    (OUT / "yellow_squares_raw.json").write_text(json.dumps(all_boxes, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
