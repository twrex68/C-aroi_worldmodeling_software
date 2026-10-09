"""Contact sheets for the eight THEMATIC subfolders of Review/3rd party Reference images/
(the Codex style study covered only 'topography and bathymetry'). Review-only helper: reads
images, writes JPEG contact sheets + an index JSON to the scratchpad. No project data touched.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageSequence

ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\Review\3rd party Reference images")
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
SKIP = {"topography and bathymetry"}
TILE = (560, 420)
COLS = 3
PAD = 24
LABEL_H = 54

try:
    FONT = ImageFont.truetype("arial.ttf", 16)
    FONT_H = ImageFont.truetype("arialbd.ttf", 24)
except Exception:
    FONT = ImageFont.load_default()
    FONT_H = FONT


def load_first_frame(p):
    im = Image.open(p)
    if getattr(im, "n_frames", 1) > 1:
        im = next(ImageSequence.Iterator(im))
    return im.convert("RGB")


index = {}
for sub in sorted(ROOT.iterdir()):
    if not sub.is_dir() or sub.name in SKIP:
        continue
    files = sorted([f for f in sub.iterdir() if f.is_file()])
    rows = (len(files) + COLS - 1) // COLS
    W = PAD + COLS * (TILE[0] + PAD)
    H = 70 + rows * (TILE[1] + LABEL_H + PAD)
    sheet = Image.new("RGB", (W, H), (245, 242, 235))
    d = ImageDraw.Draw(sheet)
    d.text((PAD, 20), f"{sub.name}  |  {len(files)} images", fill=(30, 30, 30), font=FONT_H)
    entries = []
    for i, f in enumerate(files):
        r, c = divmod(i, COLS)
        x = PAD + c * (TILE[0] + PAD)
        y = 70 + r * (TILE[1] + LABEL_H + PAD)
        try:
            im = load_first_frame(f)
            ow, oh = im.size
            im.thumbnail(TILE)
            sheet.paste(im, (x + (TILE[0] - im.size[0]) // 2, y + (TILE[1] - im.size[1]) // 2))
            status = "ok"
        except Exception as e:  # noqa
            ow = oh = 0
            status = f"ERR {type(e).__name__}"
            d.rectangle([x, y, x + TILE[0], y + TILE[1]], outline=(200, 0, 0), width=3)
        label = f"{i+1:02d} | {f.name[:60]}"
        d.text((x, y + TILE[1] + 6), label, fill=(60, 60, 60), font=FONT)
        d.text((x, y + TILE[1] + 28), f"{ow}x{oh} {status}", fill=(120, 120, 120), font=FONT)
        entries.append(dict(n=i + 1, file=f.name, w=ow, h=oh, status=status))
    out = OUT / f"contact_{sub.name.replace(' ', '_')}.jpg"
    sheet.save(out, quality=88)
    index[sub.name] = dict(sheet=str(out), entries=entries)
    print(f"{sub.name}: {len(files)} -> {out.name}")

(OUT / "index.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
