import json
from pathlib import Path

import numpy as np
from PIL import Image

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RETURNS = RET / "returns_v2"
OUT = RET / "code" / "break_crops"

reg = {e["id"]: e for e in json.loads((RETURNS / "REGISTRY_merged.json").read_text(encoding="utf-8"))}
MARKED = {"LP-F1": "PLATE_FJ_LP-F1 marked.png", "LP-F2": "PLATE_FJ_LP-F2 marked.png", "LP-F3": "PLATE_FJ_LP-F3 marked.png",
          "LP-F4": "PLATE_FJ_LP-F4 marked.png", "LP-F5": "PLATE_FJ_LP-F5 marked.png"}
MARGIN_LEFT, MARGIN_TOP = 170, 480
TIGHT_MARGIN = 25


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
fj = json.loads((RET / "code" / "r137_fjordfix_result.json").read_text(encoding="utf-8"))
remaining = fj["LP"]["still_flagged"]  # (id, dmin)
print("n remaining:", len(remaining))

# for each, need BOTH ends checked (either-end logic) -- find which end is the "far" one actually driving the flag
diag_old = json.loads((RET / "code" / "r136_diagnostics3_eitherend_result.json").read_text(encoding="utf-8"))

idxs = np.linspace(0, len(remaining) - 1, 6).astype(int)
for i in idxs:
    fid, dmin = remaining[i]
    f = by_id[fid]
    poly = f["centreline_native"]
    # just crop BOTH ends tightly
    for which, pt in (("p0", poly[0]), ("p1", poly[-1])):
        pid = which_plate(pt["y"], pt["x"])
        if pid is None:
            continue
        nb = reg[pid]["native_bbox"]; up = reg[pid]["upsample"]
        py, px = native_to_full_xy(pt["y"], pt["x"], nb, up)
        img = np.array(Image.open(RETURNS / MARKED[pid]).convert("RGB"))
        ty0, ty1 = max(0, int(py) - TIGHT_MARGIN), min(img.shape[0], int(py) + TIGHT_MARGIN)
        tx0, tx1 = max(0, int(px) - TIGHT_MARGIN), min(img.shape[1], int(px) + TIGHT_MARGIN)
        tcrop = img[ty0:ty1, tx0:tx1].copy()
        tcy, tcx = int(py) - ty0, int(px) - tx0
        up8 = np.array(Image.fromarray(tcrop).resize((tcrop.shape[1] * 6, tcrop.shape[0] * 6), Image.NEAREST))
        up8[tcy * 6:tcy * 6 + 2, :] = [0, 255, 0]
        up8[:, tcx * 6:tcx * 6 + 2] = [0, 255, 0]
        name = f"rem34_{fid}_{which}_{pid}.png"
        Image.fromarray(up8).save(OUT / name)
        print(fid, which, "dmin=", dmin, "->", name)
