"""Agent K: 4x nearest-neighbour zooms of each body on the world art with a 1-degree graticule, to inspect the clipped
edges, the W-ISL-03/04 neck and Titha's northern lobe. Read-only; writes into agent_K/art/."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
ART = PROJECT / "Review/Cearoi reference images/Cëaroi New World Map flat no grid.png"
OUT = Path(__file__).resolve().parent / "art"
W, H = 8192, 3848
LATMAX = 84.375
DLAT, DLON = 2 * LATMAX / H, 360.0 / W
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)


def px(lat, lon):
    return (LATMAX - lat) / DLAT - 0.5, lon / DLON - 0.5


art = Image.open(ART).convert("RGB")
boxes = {
    "titha": (0.8, 9.2, -10.8, 16.8),
    "mon_alar": (6.3, 7.8, -0.4, 17.6),
    "w02": (-7.0, 5.8, -11.4, 11.4),
    "w0304": (0.2, 6.8, -4.4, 10.0),
    "w06": (-1.5, 15.3, -4.8, 18.4),
    "w02_south_edge": (-9.8, 7.5, -11.2, 10.0),
    "w06_east_edge": (-2.0, 16.6, -4.3, 18.2),
}
for name, (la0, lo0, la1, lo1) in boxes.items():
    y0, x0 = px(la0, lo0)
    y1, x1 = px(la1, lo1)
    y0, x0, y1, x1 = int(y0), int(x0), int(y1), int(x1)
    crop = art.crop((x0, y0, x1, y1))
    k = 4 if (x1 - x0) < 260 else 3
    if name.endswith("edge"):
        k = 10
    im = crop.resize(((x1 - x0) * k, (y1 - y0) * k), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for lat in np.arange(np.ceil(la1), np.floor(la0) + 1):
        yy = (px(lat, 0)[0] - y0 + 0.5) * k
        d.line([(0, yy), (im.size[0], yy)], fill=(255, 255, 255), width=1)
        d.text((4, yy + 2), f"{lat:.0f}", font=F, fill=(0, 0, 0))
    for lon in np.arange(np.ceil(lo0), np.floor(lo1) + 1):
        xx = (px(0, lon)[1] - x0 + 0.5) * k
        d.line([(xx, 0), (xx, im.size[1])], fill=(255, 255, 255), width=1)
        d.text((xx + 2, 4), f"{lon:.0f}E", font=F, fill=(0, 0, 0))
    im.save(OUT / f"zoom_{name}.png")
    print(name, im.size)
