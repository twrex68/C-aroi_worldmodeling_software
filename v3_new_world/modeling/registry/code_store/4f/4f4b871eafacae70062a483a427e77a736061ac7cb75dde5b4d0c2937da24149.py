"""Agent K: what the LP and AU detail sheets draw just beyond the two clipped coasts (W-ISL-06 east of 17.6E; W-ISL-02
south of 10.72S). Renders the detail-sheet land mask (partition v17c / v17b) and the world-art island mask together on
one lat/lon panel per clip, at the art pixel. Read-only."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_native_geom_v1 as G  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFIT = RF / "c1/refit_drymatched_20260918"
OUT = Path(__file__).resolve().parent
ART = PROJECT / "Review/Cearoi reference images/Cëaroi New World Map flat no grid.png"
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
H, W = 3848, 8192
LM = 84.375
DLAT, DLON = 2 * LM / H, 360.0 / W
art = np.asarray(Image.open(ART).convert("RGB"))
artland = art[..., 2] < 180


def panel(slug, partdir, la0, la1, lo0, lo1, k=6):
    nt = G.NativeTransform.from_json(REFIT / slug / "candidate_transform.json")
    land = np.load(RF / partdir / f"{slug}_partition.npz")["land_final"].astype(bool)
    Hs, Ws = land.shape
    # inverse: world art pixel centres -> native (via exact affine inverse in world px of 481x1024)
    w00 = np.array(nt.world_yx(0.0, 0.0))
    wy = np.array(nt.world_yx(1.0, 0.0)) - w00
    wx = np.array(nt.world_yx(0.0, 1.0)) - w00
    A = np.array([[wy[0], wx[0]], [wy[1], wx[1]]])
    Ainv = np.linalg.inv(A)
    WH, WW = nt.world_shape
    y0 = int((LM - la0) / DLAT); y1 = int((LM - la1) / DLAT)
    x0 = int(lo0 / DLON); x1 = int(lo1 / DLON)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    lat = LM - (yy + 0.5) * DLAT
    lon = (xx + 0.5) * DLON
    gy = (LM - lat) / (2 * LM / WH) - 0.5
    gx = lon / (360.0 / WW) - 0.5
    d = np.stack([gy - w00[0], gx - w00[1]])
    ny = Ainv[0, 0] * d[0] + Ainv[0, 1] * d[1]
    nx = Ainv[1, 0] * d[0] + Ainv[1, 1] * d[1]
    iy, ix = np.rint(ny).astype(int), np.rint(nx).astype(int)
    inside = (iy >= 0) & (iy < Hs) & (ix >= 0) & (ix < Ws)
    sheet = np.zeros_like(inside)
    sheet[inside] = land[iy[inside], ix[inside]]
    a = artland[y0:y1, x0:x1]
    rgb = np.full(a.shape + (3,), 235, np.uint8)
    rgb[~inside] = (200, 200, 200)
    rgb[a & ~sheet] = (60, 140, 60)       # world-art land only
    rgb[sheet & ~a] = (200, 120, 40)      # detail-sheet land only
    rgb[sheet & a] = (40, 40, 160)        # both
    im = Image.fromarray(rgb).resize((rgb.shape[1] * k, rgb.shape[0] * k), Image.NEAREST)
    dr = ImageDraw.Draw(im)
    dr.text((4, 4), f"{slug} beyond the clip: green = world art only, orange = {slug} sheet only, blue = both, "
                    f"grey = outside the {slug} sheet", font=F, fill=(0, 0, 0))
    return im, dict(sheet_only_px=int((sheet & ~a).sum()), art_only_px=int((a & ~sheet).sum()),
                    both_px=int((sheet & a).sum()), inside_px=int(inside.sum()))


res = {}
im, r = panel("lp", "partition_20260924_v17c_lp", -1.6, -4.6, 15.8, 19.4)
im.save(OUT / "art/beyond_clip_w06_lp.png"); res["w06_vs_lp"] = r
im, r = panel("arisca_ulthwain", "partition_20260924_v17b_arisca_ulthwain", -7.4, -12.6, 6.0, 11.4)
im.save(OUT / "art/beyond_clip_w02_au.png"); res["w02_vs_au"] = r
print(res)
(OUT / "k06_beyond_clips.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
