"""QA overview: LP's 103 genuinely-far (either-end >25km) trunks -- plot BOTH endpoints, colour-coded by which end
is nearer a shore (even though neither is within 25km, one is always relatively closer per the diagnostic), on a
muted hillshade base with lakes (cls2) and every channel (cls3) component overlaid. Tests whether the far
endpoints cluster along a coherent line/valley -- which would BE the author's undetected waterfall channel.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
sys.path.insert(0, str(RET / "code"))
import plate_lib_ret as PL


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
diag = json.loads((RET / "code" / "r136_diagnostics3_eitherend_result.json").read_text(encoding="utf-8"))
beyond25 = diag["LP"]["beyond25_list"]  # (id, dmin, close_end)
print("n beyond25 trunks:", len(beyond25))
by_id = {f["id"]: f for f in control["features"]}

part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
cls = part["cls"]
lake_id_arr = part["lake_id"]

win_y0, win_x0, win_h, win_w = 23, 12, 3306, 8127
zD = np.load(RET / "cropped_lem" / "lp_cropped" / "lp_lem.npy").astype(np.float32)
step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])

# downsample for a manageable overview image (factor 4)
FAC = 4
zD_small = zD[::FAC, ::FAC]
cls_crop = cls[win_y0:win_y0 + win_h, win_x0:win_x0 + win_w]
cls_small = cls_crop[::FAC, ::FAC]

img = PL.base_hillshade_rgb(zD_small, np.ones_like(zD_small, bool), step_km * FAC)
img = (img.astype(np.float64) * 0.55 + 255 * 0.45).astype(np.uint8)  # mute it
is_lake = cls_small == 2
img[is_lake] = (190, 215, 235)
is_channel = cls_small == 3
img[is_channel] = (255, 80, 220)  # magenta, make every channel fragment very visible even if tiny

im = Image.fromarray(img)
dr = ImageDraw.Draw(im)


def to_px(y, x):
    return ((x - win_x0) / FAC, (y - win_y0) / FAC)


near_colour = (30, 140, 230)   # blue: the relatively-nearer end (still >25km)
far_colour = (230, 30, 30)     # red: the relatively-farther end
for fid, dmin, close_end in beyond25:
    f = by_id.get(fid)
    if f is None:
        continue
    poly = f["centreline_native"]
    p0, p1 = poly[0], poly[-1]
    near_pt, far_pt = (p0, p1) if close_end == "poly[0]" else (p1, p0)
    nx, ny = to_px(near_pt["y"], near_pt["x"])
    fx, fy = to_px(far_pt["y"], far_pt["x"])
    dr.line([(nx, ny), (fx, fy)], fill=(120, 120, 120), width=1)
    r = 3
    dr.ellipse([nx - r, ny - r, nx + r, ny + r], fill=near_colour, outline=(0, 0, 0))
    dr.ellipse([fx - r, fy - r, fx + r, fy + r], fill=far_colour, outline=(0, 0, 0))

PL.draw_legend(dr, 20, 20, [
    (near_colour, "relatively-nearer end (still >25km from any shore)", "fill"),
    (far_colour, "farther end of the same trunk", "fill"),
    ((190, 215, 235), "lake (cls 2)", "fill"),
    ((255, 80, 220), "ANY channel fragment (cls 3), all 29 shown", "fill"),
])
dr.text((20, 130), f"LP: {len(beyond25)} trunks with BOTH ends >25km from sea/lake/channel -- testing whether their "
                    "endpoints cluster along a coherent line (a possible undetected channel course).",
        fill=(0, 0, 0), font=PL.FONT_B)

out_path = RET / "plates" / "PLATE_LP_103_overview_QA.png"
im.save(out_path)
import hashlib
print("wrote", out_path, hashlib.sha256(out_path.read_bytes()).hexdigest())

# quantitative clustering check: are the "near" or "far" endpoints spatially concentrated vs scattered uniformly?
near_pts = []
far_pts = []
for fid, dmin, close_end in beyond25:
    f = by_id.get(fid)
    if f is None:
        continue
    poly = f["centreline_native"]
    p0, p1 = poly[0], poly[-1]
    near_pt, far_pt = (p0, p1) if close_end == "poly[0]" else (p1, p0)
    near_pts.append((near_pt["y"], near_pt["x"]))
    far_pts.append((far_pt["y"], far_pt["x"]))
near_arr = np.array(near_pts); far_arr = np.array(far_pts)
print("\nnear-end bbox: y", near_arr[:, 0].min(), near_arr[:, 0].max(), "x", near_arr[:, 1].min(), near_arr[:, 1].max())
print("near-end std: y", near_arr[:, 0].std(), "x", near_arr[:, 1].std())
print("far-end bbox:  y", far_arr[:, 0].min(), far_arr[:, 0].max(), "x", far_arr[:, 1].min(), far_arr[:, 1].max())
print("far-end std:  y", far_arr[:, 0].std(), "x", far_arr[:, 1].std())
