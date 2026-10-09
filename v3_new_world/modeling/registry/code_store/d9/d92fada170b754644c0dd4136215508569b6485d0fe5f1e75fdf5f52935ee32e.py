"""Agent K, Stage H proposal -- step 1: crop the world art (8192x3848, ~8 km/px) around the Farhold
world islands, read-only. Writes into the agent_K scratch folder only."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
SRC = PROJECT / "Review/Cearoi reference images"
OUT = Path(__file__).resolve().parent / "art"
OUT.mkdir(exist_ok=True)

W, H = 8192, 3848
LATMAX = 84.375


def xy(lat, lon):
    return lon * W / 360.0, (LATMAX - lat) / (2 * LATMAX) * H


for name in ["Cëaroi New World Map flat no grid.png", "Cëaroi New World Map flat grid.png",
             "Cëaroi New World Map flat oceans and seas.png"]:
    im = Image.open(SRC / name).convert("RGB")
    x0, y0 = xy(7.0, 3.0)
    x1, y1 = xy(-14.0, 21.0)
    crop = im.crop((int(x0), int(y0), int(x1), int(y1)))
    tag = name.split("flat ")[1].replace(".png", "").replace(" ", "_")
    crop.save(OUT / f"farhold_region_{tag}.png")
    crop.resize((crop.size[0] * 2, crop.size[1] * 2), Image.NEAREST).save(OUT / f"farhold_region_{tag}_x2.png")
    print(name, "crop", (int(x0), int(y0), int(x1), int(y1)), crop.size)
    # wider context: the track to LP (Farhold limb)
    x0, y0 = xy(22.0, 0.0)
    x1, y1 = xy(-16.0, 40.0)
    crop = im.crop((int(x0), int(y0), int(x1), int(y1)))
    crop.save(OUT / f"farhold_track_context_{tag}.png")
    print(" context", crop.size)
