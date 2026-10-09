import json
from pathlib import Path

import numpy as np
from PIL import Image

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RETURNS = RET / "returns_v2"
OUT = RET / "code" / "break_crops"
reg = {e["id"]: e for e in json.loads((RETURNS / "REGISTRY_merged.json").read_text(encoding="utf-8"))}
MARGIN_LEFT, MARGIN_TOP = 170, 480


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


control = robust_load(RET / "controls" / "control_LPF-b1_full.json")
by_id = {f["id"]: f for f in control["features"]}
f = by_id["LP_trunk_595"]
poly = f["centreline_native"]
p0 = poly[0]
nb = reg["LP-F2"]["native_bbox"]; up = reg["LP-F2"]["upsample"]
py = MARGIN_TOP + (p0["y"] - nb["y0"]) * up
px = MARGIN_LEFT + (p0["x"] - nb["x0"]) * up
img = np.array(Image.open(RETURNS / "PLATE_FJ_LP-F2 marked.png").convert("RGB"))
M = 80
y0, y1 = max(0, int(py) - M), min(img.shape[0], int(py) + M)
x0, x1 = max(0, int(px) - M), min(img.shape[1], int(px) + M)
crop = img[y0:y1, x0:x1].copy()
cy, cx = int(py) - y0, int(px) - x0
crop_up = np.array(Image.fromarray(crop).resize((crop.shape[1] * 4, crop.shape[0] * 4), Image.NEAREST))
crop_up[cy * 4:cy * 4 + 2, :] = [0, 255, 0]
crop_up[:, cx * 4:cx * 4 + 2] = [0, 255, 0]
Image.fromarray(crop_up).save(OUT / "LP_trunk_595_WIDER_p0.png")
print("saved, full-img xy:", px, py)
