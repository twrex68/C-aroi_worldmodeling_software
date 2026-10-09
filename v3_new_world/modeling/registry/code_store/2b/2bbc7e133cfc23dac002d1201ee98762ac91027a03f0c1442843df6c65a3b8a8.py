"""READ-ONLY: the reference crop sheet for the S11 carve probe (v3 = the version that produced
probe_reference_crops.png). v1's reference section failed on the >260-char US-relief filename; v2's
extended-path prefix did not help; v3 reads a short-path copy of that one file (arg 2).
    python carve_gap_probe_v3_refsheet.py <out dir> <short-path copy of the US relief jpg>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(sys.argv[1])
US = sys.argv[2]
REFDIR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\Review\3rd party Reference images\topography and bathymetry")
FONT = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
N = 512
refs = {
    "alabama": REFDIR / "comprehensive-alabama-rivers-shaded-relief-indepth-exploration-explore-370982632-2775876907.jpg",
    "washington": REFDIR / "washington-topographic-map-1302098401.jpg",
    "alps": REFDIR / "alps-mountain-range-3d-render-topographic-map-neutral-frank-ramspott-1471623316.jpg",
    "kansas": REFDIR / "kansas-topographic-map-476027560.jpg",
    "us_relief": Path(US),
    "pennsylvania": REFDIR / "pennsylvania-topographic-map-1035363651.jpg",
}
sheet = Image.new("RGB", (3 * (N + 8) + 8, 2 * (N + 40) + 8), (248, 246, 240))
d = ImageDraw.Draw(sheet)
for i, (k, p) in enumerate(refs.items()):
    im = Image.open(p).convert("RGB")
    w, h = im.size
    cx, cy = w // 2, h // 2
    crop = im.crop((cx - N // 2, cy - N // 2, cx + N // 2, cy + N // 2))   # native pixels, no resampling
    r, c = divmod(i, 3)
    sheet.paste(crop, (8 + c * (N + 8), 8 + r * (N + 40)))
    d.text((8 + c * (N + 8), 8 + r * (N + 40) + N + 4),
           f"{k} (native centre crop {N}px of {w}x{h})", font=FONT, fill=(0, 0, 0))
sheet.save(OUT / "probe_reference_crops.png")
print("DONE")
