"""Follow-up: F5's content around Box B and Box C showed HIGH terrain diff vs F5's OWN pristine (the opposite of
the expected 'C is the residue' story). Test the alternate hypothesis directly: does F5-marked's content at these
native locations instead match F4's pristine/marked content at the SAME native coordinates (i.e. was a chunk of
F4's image pasted into F5 at matching native registration, to align the fjord drawing across the seam)?
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RETURNS = RET / "returns_v2"
OUT = RET / "code" / "forensics_crops"

reg = {e["id"]: e for e in json.loads((RETURNS / "REGISTRY_merged.json").read_text(encoding="utf-8"))}
MARKED = {"LP-F4": "PLATE_FJ_LP-F4 marked.png", "LP-F5": "PLATE_FJ_LP-F5 marked.png"}
MARGIN_LEFT, MARGIN_TOP = 170, 480
MARGIN_PX = 60


def native_to_full_image_xy(ny, nx, nb, up):
    return MARGIN_TOP + (ny - nb["y0"]) * up, MARGIN_LEFT + (nx - nb["x0"]) * up


def load(plate_id, kind):
    path = RETURNS / (MARKED[plate_id] if kind == "marked" else reg[plate_id]["file"])
    return np.array(Image.open(path).convert("RGB"))


def crop_native_bbox_on_plate(img, nb_box, nb_plate, up, margin=MARGIN_PX):
    y0f, x0f = native_to_full_image_xy(nb_box["y0"], nb_box["x0"], nb_plate, up)
    y1f, x1f = native_to_full_image_xy(nb_box["y1"], nb_box["x1"], nb_plate, up)
    y0, y1 = int(y0f) - margin, int(y1f) + margin
    x0, x1 = int(x0f) - margin, int(x1f) + margin
    y0c, x0c = max(0, y0), max(0, x0)
    y1c, x1c = min(img.shape[0], y1), min(img.shape[1], x1)
    return img[y0c:y1c, x0c:x1c], (y0, y1, x0, x1), (y0c, y1c, x0c, x1c)


boxes_raw = json.loads((RET / "code" / "yellow_squares_raw.json").read_text(encoding="utf-8"))
boxB = boxes_raw[2]["native_bbox"]  # as detected on F5
boxC = boxes_raw[3]["native_bbox"]  # as detected on F5 only

nb_f4 = reg["LP-F4"]["native_bbox"]; up4 = reg["LP-F4"]["upsample"]
nb_f5 = reg["LP-F5"]["native_bbox"]; up5 = reg["LP-F5"]["upsample"]

f4_pristine = load("LP-F4", "pristine")
f4_marked = load("LP-F4", "marked")
f5_marked = load("LP-F5", "marked")
f5_pristine = load("LP-F5", "pristine")


def compare(name, nb_box):
    # crop on F5 (marked) at this native box
    f5_crop, want5, got5 = crop_native_bbox_on_plate(f5_marked, nb_box, nb_f5, up5)
    # crop the SAME native box location but from F4 pristine/marked (clip to F4's own native extent)
    f4p_crop, want4, got4 = crop_native_bbox_on_plate(f4_pristine, nb_box, nb_f4, up4)
    f4m_crop, _, _ = crop_native_bbox_on_plate(f4_marked, nb_box, nb_f4, up4)

    # align shapes: use the overlapping region only (both crops may clip differently at image edges)
    h = min(f5_crop.shape[0], f4p_crop.shape[0])
    w = min(f5_crop.shape[1], f4p_crop.shape[1])
    a = f5_crop[:h, :w].astype(np.int16)
    b_pristine = f4p_crop[:h, :w].astype(np.int16)
    b_marked = f4m_crop[:h, :w].astype(np.int16)

    diff_vs_f4_pristine = np.abs(a - b_pristine).sum(axis=2)
    diff_vs_f4_marked = np.abs(a - b_marked).sum(axis=2)

    Image.fromarray(f5_crop).save(OUT / f"{name}_F5marked.png")
    Image.fromarray(f4p_crop).save(OUT / f"{name}_F4pristine_sameloc.png")
    Image.fromarray(f4m_crop).save(OUT / f"{name}_F4marked_sameloc.png")

    print(name)
    print("  F4 native extent x:", nb_f4["x0"], "-", nb_f4["x0"] + nb_f4["w"], " box x:", nb_box["x0"], nb_box["x1"])
    print("  crop shapes: F5=", f5_crop.shape, "F4pristine_sameloc=", f4p_crop.shape)
    print(f"  F5marked vs F4pristine(sameloc): mean={diff_vs_f4_pristine.mean():.2f} frac>20={np.mean(diff_vs_f4_pristine>20):.4f}")
    print(f"  F5marked vs F4marked(sameloc):   mean={diff_vs_f4_marked.mean():.2f} frac>20={np.mean(diff_vs_f4_marked>20):.4f}")


compare("B", boxB)
compare("C", boxC)
