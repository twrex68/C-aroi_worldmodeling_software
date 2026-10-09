"""R137 item 2/3: narrows zoom plate -- the proposed channel course through the plain strip, lake/sea levels
labelled, fresh/salt tagged strokes shown, for the author's confirm/veto. No terrain touched."""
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
ch = control["r137_channel_create"]
side_summary = control["r137_channel_side_summary"]
by_id = {f["id"]: f for f in control["features"]}

part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
cls = part["cls"]
lake_id_arr = part["lake_id"]

zD_full = np.load(RET / "cropped_lem" / "lp_cropped" / "lp_lem.npy").astype(np.float32)
Zy0, Zx0 = 23, 12
step_km = 2.0446

course_ys = [c["y"] for c in ch["course_native"]]
course_xs = [c["x"] for c in ch["course_native"]]
PAD = 40
y0, y1 = int(min(course_ys)) - PAD, int(max(course_ys)) + PAD
x0, x1 = int(min(course_xs)) - PAD, int(max(course_xs)) + PAD
ly0, ly1 = y0 - Zy0, y1 - Zy0
lx0, lx1 = x0 - Zx0, x1 - Zx0
ly0, lx0 = max(0, ly0), max(0, lx0)
ly1, lx1 = min(zD_full.shape[0], ly1), min(zD_full.shape[1], lx1)

z_crop = zD_full[ly0:ly1, lx0:lx1]
cls_crop = cls[ly0 + Zy0:ly1 + Zy0, lx0 + Zx0:lx1 + Zx0]
img = PL.base_hillshade_rgb(z_crop, np.ones_like(z_crop, bool), step_km)
img[cls_crop == 2] = (190, 215, 235)  # lake
img[cls_crop == 0] = (100, 150, 195)  # sea (darker blue to distinguish)
img[cls_crop == 1] = (150, 190, 220)  # fjord

UPSCALE = 14
img_up = np.array(Image.fromarray(img).resize((img.shape[1] * UPSCALE, img.shape[0] * UPSCALE), Image.NEAREST))
im = Image.fromarray(img_up)
dr = ImageDraw.Draw(im)


def to_px(y, x):
    return ((x - (lx0 + Zx0)) * UPSCALE, (y - (ly0 + Zy0)) * UPSCALE)


# proposed course
course_pts = [to_px(c["y"], c["x"]) for c in ch["course_native"]]
dr.line(course_pts, fill=(255, 140, 0), width=4)
for p in (course_pts[0], course_pts[-1]):
    dr.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], fill=(255, 140, 0), outline=(0, 0, 0))

# crossing endpoints
ce = ch["crossing_endpoints"]
lp = to_px(*ce["lake_shore_native"])
sp = to_px(*ce["sea_shore_native"])
dr.ellipse([lp[0] - 10, lp[1] - 10, lp[0] + 10, lp[1] + 10], outline=(255, 0, 255), width=3)
dr.ellipse([sp[0] - 10, sp[1] - 10, sp[0] + 10, sp[1] + 10], outline=(255, 0, 255), width=3)

# fresh/salt strokes
for f in control["features"]:
    side = f.get("channel_side")
    if side is None:
        continue
    poly = f["centreline_native"]
    pts = [to_px(p["y"], p["x"]) for p in poly]
    pts_in = [p for p in pts if -200 <= p[0] <= im.width + 200 and -200 <= p[1] <= im.height + 200]
    if len(pts_in) < 2:
        continue
    colour = (30, 160, 230) if side == "fresh" else (220, 30, 180)
    dr.line(pts, fill=colour, width=2)

# compose onto a larger canvas: map on top, legend + caption text in a footer below
FOOTER_H = 330
canvas = Image.new("RGB", (max(im.width, 1350), im.height + FOOTER_H), (255, 255, 255))
canvas.paste(im, (0, 0))
dr = ImageDraw.Draw(canvas)
PL.draw_legend(dr, 20, im.height + 10, [
    ((255, 140, 0), "PROPOSED channel course -- the short pinch crossing (record-only, NOT carved)", "line"),
    ((255, 0, 255), "lake-shore / sea-shore crossing endpoints", "outline"),
    ((30, 160, 230), "fresh-side strokes (30 northern-lake lake_draining group)", "line"),
    ((220, 30, 180), "salt-side strokes (coastal, within 100km NE of narrows)", "line"),
    ((190, 215, 235), "lake (cls 2)", "fill"),
    ((100, 150, 195), "sea (cls 0)", "fill"),
])
ty = im.height + 10 + 6 * 20 + 10
dr.text((20, ty), f"Lake 1 surface level: {ch['receiving_levels']['upstream_level_m']:.1f} m  |  "
                   f"Sea level: {ch['receiving_levels']['downstream_sea_level_m']:.1f} m  |  "
                   f"Drop: {ch['receiving_levels']['drop_m']:.1f} m (a WATERFALL over this short crossing)  |  "
                   f"course length: {ch['course_length_km']:.1f} km "
                   f"| width (PROPOSED): {ch['width_km']} km", fill=(0, 0, 0), font=PL.FONT_B)
for i, line in enumerate(PL.wrap_text(
        "REVISED from the first version (which traced 98km along the lake's own edge, flat at lake level -- wrong, "
        "superseded). This is the minimal lake-shore-to-sea-shore land crossing found by nearest-boundary-point "
        "search: the channel does not exist in the partition's water classes (the lake is separated from the sea "
        "by this ~8km strip of PLAIN, cls=12) -- it is PROPOSED authored geography for your confirm/veto, not "
        "discovered data. No terrain has been touched. Semantics: the waterfall drop itself (the full 84.5m fall "
        "over this short crossing), not the R12 staircase -- the staircase belongs between the lakes INSIDE the "
        "Carrand system, per your correction.", 130).split("\n")):
    dr.text((20, ty + 28 + i * 18), line, fill=(180, 60, 0), font=PL.FONT)
for i, line in enumerate(PL.wrap_text(
        f"Fresh-side: {side_summary['fresh_count']} features (the 30 northern-lake lake_draining group). "
        f"Salt-side: {side_summary['salt_count']} (only LP_trunk_766, 57.9km away) -- 'several' expected per your "
        "wording; this may be because the marked plates don't extend far enough NE to capture more coastal "
        "strokes, or because my 100km/NE-of-narrows criteria are too strict. Flagging rather than forcing more "
        "matches.", 130).split("\n")):
    dr.text((20, ty + 170 + i * 18), line, fill=(180, 60, 0), font=PL.FONT)

out_path = RET / "plates" / "PLATE_LP_narrows_zoom.png"
canvas.save(out_path)
import hashlib
print("wrote", out_path, hashlib.sha256(out_path.read_bytes()).hexdigest(), "size", canvas.size)
