"""R137-2 verification step: crop the MARKED plate at the far-end of several flagged trunks to check visually
whether ink continues beyond the extracted endpoint (broken at a gridline/boundary/shading dip), before committing
to a full gap-tolerant re-extraction."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RETURNS = RET / "returns_v2"
OUT = RET / "code" / "break_crops"
OUT.mkdir(exist_ok=True)

reg = {e["id"]: e for e in json.loads((RETURNS / "REGISTRY_merged.json").read_text(encoding="utf-8"))}
MARKED = {"LP-F1": "PLATE_FJ_LP-F1 marked.png", "LP-F2": "PLATE_FJ_LP-F2 marked.png", "LP-F3": "PLATE_FJ_LP-F3 marked.png",
          "LP-F4": "PLATE_FJ_LP-F4 marked.png", "LP-F5": "PLATE_FJ_LP-F5 marked.png"}
MARGIN_LEFT, MARGIN_TOP = 170, 480
CROP_MARGIN = 150
TIGHT_MARGIN = 18


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


def native_to_full_xy(ny, nx, nb, up):
    return MARGIN_TOP + (ny - nb["y0"]) * up, MARGIN_LEFT + (nx - nb["x0"]) * up


def which_plate(ny, nx):
    for pid, e in reg.items():
        if pid.startswith("LP") and pid != "LP-F6":
            nb = e["native_bbox"]
            if nb["y0"] <= ny <= nb["y0"] + nb["h"] and nb["x0"] <= nx <= nb["x0"] + nb["w"]:
                return pid
    return None


control = robust_load(RET / "controls" / "control_LPF-b1_full.json")
by_id = {f["id"]: f for f in control["features"]}
diag = json.loads((RET / "code" / "r136_diagnostics3_eitherend_result.json").read_text(encoding="utf-8"))
beyond = diag["LP"]["beyond25_list"]

# pick a spread: a few from each visible cluster (by far-end x)
picks = []
for fid, dmin, close_end in beyond:
    f = by_id.get(fid)
    if f is None:
        continue
    poly = f["centreline_native"]
    far_pt = poly[-1] if close_end == "poly[0]" else poly[0]
    picks.append((fid, far_pt["y"], far_pt["x"], len(poly)))

picks.sort(key=lambda p: p[2])
# sample ~8 spread across the x range
idxs = np.linspace(0, len(picks) - 1, 8).astype(int)
sample = [picks[i] for i in idxs]

for fid, fy, fx, npts in sample:
    pid = which_plate(fy, fx)
    if pid is None:
        print(fid, "far end", fy, fx, "-> NOT within any single plate's native_bbox (could be a merge-seam feature)")
        continue
    nb = reg[pid]["native_bbox"]; up = reg[pid]["upsample"]
    py, px = native_to_full_xy(fy, fx, nb, up)
    img = np.array(Image.open(RETURNS / MARKED[pid]).convert("RGB"))
    y0, y1 = max(0, int(py) - CROP_MARGIN), min(img.shape[0], int(py) + CROP_MARGIN)
    x0, x1 = max(0, int(px) - CROP_MARGIN), min(img.shape[1], int(px) + CROP_MARGIN)
    crop = img[y0:y1, x0:x1].copy()
    # mark the extracted endpoint with a crosshair
    cy, cx = int(py) - y0, int(px) - x0
    crop[max(0, cy - 1):cy + 2, :] = [0, 255, 0]
    crop[:, max(0, cx - 1):cx + 2] = [0, 255, 0]
    out_name = f"{fid.replace('/', '_')}_{pid}_farend.png"
    Image.fromarray(crop).save(OUT / out_name)

    # tight crop + 8x upscale (nearest) so individual pixels / thin gridlines are clearly visible
    ty0, ty1 = max(0, int(py) - TIGHT_MARGIN), min(img.shape[0], int(py) + TIGHT_MARGIN)
    tx0, tx1 = max(0, int(px) - TIGHT_MARGIN), min(img.shape[1], int(px) + TIGHT_MARGIN)
    tcrop = img[ty0:ty1, tx0:tx1].copy()
    tcy, tcx = int(py) - ty0, int(px) - tx0
    tcrop_up = np.array(Image.fromarray(tcrop).resize((tcrop.shape[1] * 8, tcrop.shape[0] * 8), Image.NEAREST))
    tcrop_up[tcy * 8:tcy * 8 + 2, :] = [0, 255, 0]
    tcrop_up[:, tcx * 8:tcx * 8 + 2] = [0, 255, 0]
    tight_name = f"{fid.replace('/', '_')}_{pid}_farend_TIGHT8x.png"
    Image.fromarray(tcrop_up).save(OUT / tight_name)
    print(fid, "kind pts=", npts, "-> plate", pid, "full-img xy=", (px, py), "saved", out_name, "and", tight_name)
