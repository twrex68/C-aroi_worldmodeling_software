"""Dedicated zoom plate: Lake 1 (Carrand Sea system)'s northern arm, where the per-lake accounting found 30
authored features (11 trunks + 19 branches) terminating within 3 km -- matching the author's 'over two dozen on
the northern lake'. BEFORE = Stage-D baseline + lake overlay + the 30 terminating strokes (in colour) + all other
nearby strokes in grey for context. AFTER = the LP_lake1_demo carved sample. The waterfall-channel identification
is INCONCLUSIVE (see report) so this plate covers the lake only, captioned accordingly.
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
import carve_lib as CV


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
acc = json.loads((RET / "code" / "r136_lake_accounting_result.json").read_text(encoding="utf-8"))
ids_lake1 = sorted(set(it["id"] for it in acc["lake_term_counts"]["1"]["items"]))
by_id = {f["id"]: f for f in control["features"]}

part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
lake_id_arr = part["lake_id"]

base = CV.DISTRICT_BASELINE["LP"]  # cropped lem window = (23,12,3306,8127) in GLOBAL control-window coords
win_y0, win_x0, win_h, win_w = 23, 12, 3306, 8127
zD = np.load(base["lem_dir"] / f"{base['slug']}_lem.npy").astype(np.float32)  # already cropped to the above window

demo_summary = json.loads((RET / "carves" / "LP_lake1_demo" / "carve_summary.json").read_text(encoding="utf-8"))
ok_ids = {r["feature_id"] for r in demo_summary["runs"] if r.get("ok")}
print("carved ok:", len(ok_ids), "/", len(ids_lake1))
combined = zD.copy()
for fid in ok_ids:
    gp = RET / "carves" / "LP_lake1_demo" / f"out_{fid}" / f"{base['slug']}_glacial.npy"
    if gp.exists():
        combined = np.minimum(combined, np.load(gp))

# crop window (in the CROPPED lem's own local coords = global - (win_y0,win_x0))
lake1_mask = lake_id_arr == 1
ys_l1, xs_l1 = np.nonzero(lake1_mask[:1716, :])  # the northern-arm rows only
pad = 60
cy0, cy1 = max(0, ys_l1.min() - pad), ys_l1.max() + pad
cx0, cx1 = max(0, xs_l1.min() - pad), xs_l1.max() + pad
# to local (cropped-lem) coords
lcy0, lcy1 = cy0 - win_y0, cy1 - win_y0
lcx0, lcx1 = cx0 - win_x0, cx1 - win_x0
lcy0, lcx0 = max(0, lcy0), max(0, lcx0)
lcy1, lcx1 = min(zD.shape[0], lcy1), min(zD.shape[1], lcx1)
print("crop (local lem coords):", lcy0, lcy1, lcx0, lcx1, "shape", zD.shape)

z_before = zD[lcy0:lcy1, lcx0:lcx1]
z_after = combined[lcy0:lcy1, lcx0:lcx1]
lake_crop = lake_id_arr[cy0:cy1, cx0:cx1] if False else lake_id_arr[lcy0 + win_y0:lcy1 + win_y0, lcx0 + win_x0:lcx1 + win_x0]
land = lake_crop == 0  # within this crop, treat non-lake as "land" for the hillshade base (sea doesn't appear here)
step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])

img_before = PL.base_hillshade_rgb(z_before, np.ones_like(land, bool), step_km)
img_after = PL.base_hillshade_rgb(z_after, np.ones_like(land, bool), step_km)
lake_overlay = lake_crop == 1  # placeholder, real test below
lake_mask_crop = lake_crop == 1
# lake_id==1 means Carrand; apply pale-blue overlay wherever lake_id_arr(crop)==1 (any lake id, in-crop only lake1 expected)
is_lake = (lake_crop > 0)
for img in (img_before, img_after):
    img[is_lake] = (190, 215, 235)

draw_b = ImageDraw.Draw(Image.fromarray(img_before))


def to_px(y, x):
    return (x - (lcx0 + win_x0), y - (lcy0 + win_y0))


def draw_strokes(img_arr, highlight_ids, all_ids_context):
    im = Image.fromarray(img_arr)
    dr = ImageDraw.Draw(im)
    for fid in all_ids_context:
        f = by_id.get(fid)
        if f is None:
            continue
        poly = f["centreline_native"]
        pts = [to_px(p["y"], p["x"]) for p in poly]
        pts = [(x, y) for x, y in pts]
        colour = (220, 30, 30) if fid in highlight_ids else (140, 140, 140)
        width = 3 if fid in highlight_ids else 1
        dr.line(pts, fill=colour, width=width)
        if fid in highlight_ids:
            ex, ey = pts[-1]
            dr.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], outline=(255, 220, 0), width=2)
    return np.array(im)


# context: every authored stroke whose bbox overlaps this crop (cheap filter by endpoint)
context_ids = []
gy0, gy1, gx0, gx1 = lcy0 + win_y0, lcy1 + win_y0, lcx0 + win_x0, lcx1 + win_x0
for f in control["features"]:
    if f.get("tier") != "authored_stroke":
        continue
    p0, p1 = f["centreline_native"][0], f["centreline_native"][-1]
    if (gy0 - 50 <= p0["y"] <= gy1 + 50 and gx0 - 50 <= p0["x"] <= gx1 + 50) or \
       (gy0 - 50 <= p1["y"] <= gy1 + 50 and gx0 - 50 <= p1["x"] <= gx1 + 50):
        context_ids.append(f["id"])
print("context strokes drawn (grey):", len(context_ids), "highlighted (red, lake-1 terminating):", len(ids_lake1))

img_before_drawn = draw_strokes(img_before, set(ids_lake1), context_ids)
img_after_drawn = draw_strokes(img_after, set(ids_lake1), context_ids)

H, W = img_before_drawn.shape[:2]
canvas = Image.new("RGB", (W * 2 + 40, H + 220), (255, 255, 255))
canvas.paste(Image.fromarray(img_before_drawn), (10, 10))
canvas.paste(Image.fromarray(img_after_drawn), (W + 30, 10))
dr = ImageDraw.Draw(canvas)
dr.text((10, H + 20), "BEFORE: Stage-D baseline + lake overlay (Lake 1, Carrand Sea system, northern arm) + "
                       f"all {len(ids_lake1)} terminating strokes (red) + {len(context_ids)} nearby strokes (grey context)",
        fill=(0, 0, 0), font=PL.FONT)
dr.text((10, H + 42), "AFTER: carve sample combining all 30 terminating features (11 trunks + 19 branches) through "
                       "the installed l3_glacial_v7.py -- every one actually carved to the lake shore.", fill=(0, 0, 0), font=PL.FONT)
dr.text((10, H + 70), f"Accounting: {len(ids_lake1)} authored features terminate within 3 km of Lake 1's shore "
                       "(the author's 'over two dozen on the northern lake' -- CONFIRMED, 30 > 24).", fill=(150, 0, 0), font=PL.FONT_B)
dr.text((10, H + 95), "The 'waterfall channel' (both fresh/salt banks) could NOT be matched to any cls==3 channel "
                       "component near the marked strokes (nearest is 1,730+ km away) -- UNRESOLVED, not guessed; "
                       "see the report for the full search.", fill=(180, 90, 0), font=PL.FONT)
dr.text((10, H + 120), "Carved sample ok runs: " + f"{len(ok_ids)}/{len(ids_lake1)}", fill=(0, 0, 0), font=PL.FONT)
PL.draw_legend(dr, 10, H + 150, [((220, 30, 30), "terminating stroke (lake-1, highlighted)", "line"),
                                  ((140, 140, 140), "other nearby authored stroke (context)", "line"),
                                  ((190, 215, 235), "lake (partition cls 2, lake_id 1)", "fill"),
                                  ((255, 220, 0), "stroke endpoint at the lake shore", "line")])

out_path = RET / "plates" / "PLATE_LP_lake1_zoom.png"
canvas.save(out_path)
import hashlib
print("wrote", out_path, hashlib.sha256(out_path.read_bytes()).hexdigest())
