"""READ-ONLY probe. (1) Lake outlines: the partition's lake edge drawn over the 8K source art at 1:1 for LP's five
great lakes and Ela Tarem's lakes, to see whether the straight-segment outlines are in the drawing or in the
extraction. (2) The world islands on the world map art (Titha, Mon Alar, W-ISL-02/03/04/06) at native pixels.
(3) The OP-STRUCT block fields (uplift_blk_m, theta, coherence) for LP. Writes to the scratchpad only."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_sheet_geom_v2 as SG   # noqa: E402

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SRC = PROJECT / "Review/Cearoi reference images"
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
Image.MAX_IMAGE_PIXELS = None

# ---- (1) lakes ------------------------------------------------------------------------------------------------
tiles = []
for slug, srcname in (("lp", "Lishan and Palantine V2 flat no grid.png"), ("ela_tarem", "Ela Tarëm hill extent.png")):
    pz = np.load(SG.partition_path(slug), allow_pickle=False); lake = pz["lake_id"]; cls = pz["cls"]
    H, W = lake.shape
    src = Image.open(SRC / srcname).convert("RGB")
    sw, sh = src.size
    print(slug, "partition", (H, W), "source", (sh, sw))
    sx, sy = sw / W, sh / H
    ids, cnt = np.unique(lake[lake > 0], return_counts=True)
    order = np.argsort(-cnt)[:4]
    for k in order:
        lid = int(ids[k]); m = lake == lid
        ys, xs = np.nonzero(m)
        cy, cx = int(ys.mean()), int(xs.mean())
        half = int(max(np.ptp(ys), np.ptp(xs)) * 0.6) + 40
        y0, y1 = max(0, cy - half), min(H, cy + half); x0, x1 = max(0, cx - half), min(W, cx + half)
        crop = src.crop((int(x0 * sx), int(y0 * sy), int(x1 * sx), int(y1 * sy))).resize((x1 - x0, y1 - y0))
        arr = np.asarray(crop).copy()
        edge = m[y0:y1, x0:x1] & ~ndimage.binary_erosion(m[y0:y1, x0:x1])
        edge = ndimage.binary_dilation(edge, iterations=max(1, (y1 - y0) // 600))
        arr[edge] = (255, 0, 0)
        im = Image.fromarray(arr)
        s = 560 / max(im.size); im = im.resize((int(im.size[0] * s), int(im.size[1] * s)))
        # straightness: polygon approximation vertex count vs perimeter (Douglas-Peucker on the outline)
        per = int(edge.sum())
        tiles.append((im, f"{slug} lake {lid}: {int(m.sum()):,} px, outline {per:,} px; red = partition edge over the source art"))
        # perimeter/area ratio vs a circle of the same area (roundness index)
        A = float(m.sum()); P = float((m & ~ndimage.binary_erosion(m)).sum())
        print(f"  lake {lid}: area {A:,.0f} px, edge {P:,.0f} px, compactness 4piA/P^2 = {4*np.pi*A/max(P,1)**2:.3f}")
cols = 4; rows = (len(tiles) + cols - 1) // cols
plate = Image.new("RGB", (cols * 576 + 8, rows * 600 + 8), (248, 246, 240)); d = ImageDraw.Draw(plate)
for i, (im, lab) in enumerate(tiles):
    r, c = divmod(i, cols); x, y = 8 + c * 576, 8 + r * 600
    plate.paste(im, (x, y)); d.text((x, y + 566), lab[:95], font=F, fill=(0, 0, 0))
plate.save(OUT / "lake_outlines_vs_source.png")

# ---- (2) world islands on the world art ----------------------------------------------------------------------
wm = Image.open(SRC / "Cëaroi New World Map flat no grid.png").convert("RGB"); ww, wh = wm.size
print("world art", wm.size)
ppd = ww / 360.0; lat_span = 2 * 84.375
isl = {"Titha (W-ISL-01)": (-5.0, 13.0), "Mon Alar (W-ISL-05)": (2.63, 12.96), "W-ISL-03": (-1.18, 8.65), "W-ISL-04": (-3.03, 8.29), "W-ISL-06 (UNLEDGERED-B)": (-3.37, 16.89)}
tiles = []
for name, (lat, lon) in isl.items():
    x = int(lon * ppd); y = int((84.375 - lat) / lat_span * wh)
    r = 160
    crop = wm.crop((x - r, y - r, x + r, y + r)).resize((560, 560), Image.NEAREST)
    tiles.append((crop, f"{name} at {lat}, {lon}: {2*r} px = {2*r*360/ww*183.47:.0f} km wide, world art native px (x{560/(2*r):.1f})"))
plate = Image.new("RGB", (len(tiles) * 576 + 8, 600), (248, 246, 240)); d = ImageDraw.Draw(plate)
for i, (im, lab) in enumerate(tiles):
    plate.paste(im, (8 + i * 576, 8)); d.text((8 + i * 576, 574), lab[:95], font=F, fill=(0, 0, 0))
plate.save(OUT / "world_islands_on_world_art.png")

# ---- (3) OP-STRUCT fields --------------------------------------------------------------------------------------
z = np.load(RF / "opstruct_20260920_v1/lp_struct.npz", allow_pickle=True)
j = json.loads((RF / "opstruct_20260920_v1/lp_struct.json").read_text(encoding="utf-8"))
print("opstruct json keys:", list(j.keys())[:20])
u = z["uplift_blk_m"]; th = z["theta_deg"]; co = z["coherence"]; src_ = z["source"]
print("uplift_blk_m: nonzero blocks", int((u > 0).sum()), "range", float(u[u > 0].min()) if (u > 0).any() else None, float(u.max()))
print("coherence: p50", float(np.median(co[co > 0])) if (co > 0).any() else None, " source codes", np.unique(src_))
print("_meta:", (j.get("method") or j.get("note") or str(j)[:600])[:600])
