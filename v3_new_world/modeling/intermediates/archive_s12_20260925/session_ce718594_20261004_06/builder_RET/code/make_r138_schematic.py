"""R138 confirmation plate: a levels-and-falls schematic (profile: 4 lakes >=500m -> re-derived staircase -> falls
head -> stepped ~400m falls -> sea) + a map panel showing the registered yellow box (falls site), the red-circle
basin-raise extent, and the falls course, for the author's confirm/veto before the LP rebuild consumes this.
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
falls = control["r138_falls_create"]
raise_obj = control["lake_basin_raise"]

W, H = 1700, 1150
img = Image.new("RGB", (W, H), (255, 255, 255))
dr = ImageDraw.Draw(img)
dr.text((20, 10), "R138 levels-and-falls schematic -- LP, Carrand/Saral 4-lake system (author confirm/veto before the LP rebuild)",
        fill=(0, 0, 0), font=PL.FONT_B)

# ---- Panel 1: profile schematic (not to real distance scale -- a levels diagram) ----
PX0, PY0, PW, PH = 40, 60, 900, 480
dr.rectangle([PX0, PY0, PX0 + PW, PY0 + PH], outline=(0, 0, 0))
dr.text((PX0, PY0 - 22), "PROFILE (schematic, not to horizontal scale): 4 lakes >=500m -> staircase -> falls head -> stepped falls -> sea",
        fill=(0, 0, 0), font=PL.FONT_B)

sea_y = PY0 + PH - 20
lake_y = PY0 + 40
dr.line([(PX0, sea_y), (PX0 + PW, sea_y)], fill=(100, 150, 195), width=3)
dr.text((PX0 + PW - 60, sea_y + 4), "sea 0m", fill=(0, 80, 150), font=PL.FONT)

# 4 lakes at left, staircase, falls head, stepped falls to sea
lake_x = [PX0 + 40, PX0 + 140, PX0 + 240, PX0 + 340]
lake_names = ["Carrand", "Wuran*", "Osul*", "Saral"]
for lx, name in zip(lake_x, lake_names):
    dr.rectangle([lx, lake_y, lx + 70, lake_y + 20], fill=(190, 215, 235), outline=(0, 0, 0))
    dr.text((lx, lake_y - 16), name, fill=(0, 0, 0), font=PL.FONT)
dr.text((lake_x[0], lake_y + 24), ">=500m (design; current Carrand=84.5m [+415.5m], Saral=287.4m [+212.6m])", fill=(150, 0, 0), font=PL.FONT)

# staircase down to falls head
stair_x0 = PX0 + 420
stair_y0 = lake_y + 10
n_stair = 3
for i in range(n_stair):
    x0 = stair_x0 + i * 40
    y0 = stair_y0 + i * 50
    dr.line([(x0, y0), (x0 + 40, y0)], fill=(100, 70, 40), width=3)
    dr.line([(x0 + 40, y0), (x0 + 40, y0 + 50)], fill=(100, 70, 40), width=3)
dr.text((stair_x0, stair_y0 - 20), "R12 staircase (re-derived above 500m)", fill=(0, 0, 0), font=PL.FONT)

falls_head_x = stair_x0 + n_stair * 40 + 20
falls_head_y = stair_y0 + n_stair * 50
dr.ellipse([falls_head_x - 5, falls_head_y - 5, falls_head_x + 5, falls_head_y + 5], fill=(0, 150, 0))
dr.text((falls_head_x - 10, falls_head_y + 8), "falls head", fill=(0, 100, 0), font=PL.FONT)

# stepped falls
steps = falls["step_drops_m"]
total = falls["total_drop_m"]
fx = falls_head_x
fy = falls_head_y
falls_px_h = sea_y - falls_head_y
cum = 0.0
colors = [(200, 30, 30), (220, 90, 20), (230, 150, 10), (30, 130, 200), (120, 60, 180), (0, 150, 120)]
for i, d in enumerate(steps):
    cum += d
    nx = fx + 50
    ny = falls_head_y + int(falls_px_h * cum / total)
    dr.line([(fx, fy), (fx, ny)], fill=colors[i % len(colors)], width=5)
    dr.line([(fx, ny), (nx, ny)], fill=colors[i % len(colors)], width=5)
    dr.ellipse([fx - 6, ny - 4, fx + 6, ny + 6], outline=(0, 0, 150), width=2)  # plunge pool
    dr.text((nx + 4, ny - 8), f"step {i+1}: -{d:.0f}m", fill=colors[i % len(colors)], font=PL.FONT)
    fx, fy = nx, ny
dr.line([(fx, fy), (fx, sea_y)], fill=(100, 150, 195), width=3)
dr.text((PX0 + 10, PY0 + PH + 4), f"Total drop: {total:.0f}m in {len(steps)} steps ({'/'.join(f'{d:.0f}' for d in steps)}m) "
                                    "with plunge pools -- 'several dramatic falls', [PROPOSED]", fill=(0, 0, 0), font=PL.FONT_B)

# ---- Panel 2: map registration ----
MX0, MY0 = 1000, 60
MW, MH = 650, 480
dr.rectangle([MX0, MY0, MX0 + MW, MY0 + MH], outline=(0, 0, 0))
dr.text((MX0, MY0 - 22), "MAP: registered falls box (yellow) + 4-lake raise extent (red, from the routing ledger) + falls course",
        fill=(0, 0, 0), font=PL.FONT_B)

part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
cls = part["cls"]
lake_id_arr = part["lake_id"]
interior = raise_obj["raise_extent_TRUE_INTERIOR"]
raise_bbox = interior["native_mask_bbox"]
raise_mask = np.load(RET / "code" / "r138_raise_mask_native.npy")  # shape == native_mask_shape, origin y0/x0
pad = 150
my0, my1 = int(raise_bbox["y0"]) - pad, int(raise_bbox["y1"]) + pad
mx0, mx1 = int(raise_bbox["x0"]) - pad, int(raise_bbox["x1"]) + pad
my0, mx0 = max(0, my0), max(0, mx0)
my1, mx1 = min(cls.shape[0], my1), min(cls.shape[1], mx1)
cls_crop = cls[my0:my1, mx0:mx1]
FAC = max(1, (my1 - my0) // MH + 1, (mx1 - mx0) // MW + 1)
cls_small = cls_crop[::FAC, ::FAC]
map_img = np.full(cls_small.shape + (3,), (210, 190, 150), np.uint8)
map_img[cls_small == 0] = (100, 150, 195)
map_img[cls_small == 1] = (150, 190, 220)
map_img[cls_small == 2] = (190, 215, 235)

# overlay the TRUE raise-interior mask (not a bbox) as a translucent red tint, cropped/aligned to this same window
mask_y0, mask_x0 = raise_bbox["y0"], raise_bbox["x0"]
pasted = np.zeros(cls_crop.shape, bool)
src_y0 = max(0, my0 - mask_y0); src_x0 = max(0, mx0 - mask_x0)
dst_y0 = max(0, mask_y0 - my0); dst_x0 = max(0, mask_x0 - mx0)
h = min(raise_mask.shape[0] - src_y0, cls_crop.shape[0] - dst_y0)
w = min(raise_mask.shape[1] - src_x0, cls_crop.shape[1] - dst_x0)
if h > 0 and w > 0:
    pasted[dst_y0:dst_y0 + h, dst_x0:dst_x0 + w] = raise_mask[src_y0:src_y0 + h, src_x0:src_x0 + w]
pasted_small = pasted[::FAC, ::FAC]
tint = np.array([220, 20, 20])
map_img[pasted_small] = (map_img[pasted_small] * 0.55 + tint * 0.45).astype(np.uint8)

map_im = Image.fromarray(map_img).resize((MW, MH), Image.NEAREST)
img.paste(map_im, (MX0, MY0))


def mx_to_px(y, x):
    return MX0 + (x - mx0) / FAC * (MW / map_img.shape[1]), MY0 + (y - my0) / FAC * (MH / map_img.shape[0])


# yellow falls box
fb = falls["registration"]["native_bbox"]
fp0 = mx_to_px(fb["y0"], fb["x0"]); fp1 = mx_to_px(fb["y1"], fb["x1"])
dr.rectangle([fp0[0], fp0[1], fp1[0], fp1[1]], outline=(230, 200, 0), width=3)
# falls course
course_pts = [mx_to_px(c["y"], c["x"]) for c in falls["course_native"]]
dr.line(course_pts, fill=(230, 100, 0), width=3)
dr.text((MX0 + 4, MY0 + MH - 20), f"raise interior: {interior['area_km2']:,.0f} km^2 (true circled shape, "
                                    f"{interior['area_km2']/interior['old_bbox_area_km2']:.1%} of the old bbox)",
        fill=(255, 255, 255), font=PL.FONT_B)

PL.draw_legend(dr, MX0, MY0 + MH + 10, [
    ((220, 20, 20), "4-lake raise TRUE INTERIOR (rasterized from the red circle)", "fill"),
    ((230, 200, 0), "falls site (author's yellow box, LP-east plate)", "outline"),
    ((230, 100, 0), "falls course (PROPOSED)", "line"),
    ((190, 215, 235), "lake (cls 2)", "fill"), ((100, 150, 195), "sea (cls 0)", "fill"),
])

# ---- caption / notes ----
cap_y = PY0 + PH + 40
notes = [
    "Registration: yellow box matched to PLATE_LP_east_confirmation.png (sha 3a8adb97...), AFTER panel, inverted "
    "through the exact east-sub-window panel transform. Red circle matched to the staged routing-ledger plate "
    "('4 lake system.png'), converted lat/lon -> LP native via the sheet's own refit affine transform.",
    "Cross-check: of LP's 5 named lake bodies, only lake_id 1 (Carrand/Wuran/Osul, one connected body, 100% of "
    "sampled px inside) and lake_id 3 (Saral, 100% inside) fall inside the rasterized TRUE INTERIOR of the red "
    "circle (lakes 2/4/5: 0% inside) -- confirming the author's 'four lakes' and validating the registration "
    "independently of the pixel math. Saral's current level measured at 287.4m (flat, same method as Carrand).",
    "The r137 8.18km pinch-crossing proposal is SUPERSEDED: that site is an artifact of earlier freshwater-"
    "retention modeling, not canon geography, per the author. The falls now sit at the registered yellow-box "
    "location instead.",
    "All of this is a CHAIN-INPUT DIRECTIVE (lake_basin_raise, r138_falls_create) -- record-only in the control; "
    "nothing has been carved, raised, or otherwise modified in any preview array by hand.",
]
for i, note in enumerate(notes):
    for j, line in enumerate(PL.wrap_text(note, 150).split("\n")):
        dr.text((40, cap_y + i * 70 + j * 16), line, fill=(0, 0, 0) if i < 3 else (150, 0, 0), font=PL.FONT)

out_path = RET / "plates" / "PLATE_LP_r138_falls_raise_schematic.png"
img.save(out_path)
import hashlib
print("wrote", out_path, hashlib.sha256(out_path.read_bytes()).hexdigest())
