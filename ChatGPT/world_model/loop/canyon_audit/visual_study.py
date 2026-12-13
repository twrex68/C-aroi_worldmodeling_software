"""Make a visual diagnostic from two saved surfaces. No new terrain is registered."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

out = Path(__file__).resolve().parent
world = out.parents[1]
with np.load(world / "evidence/c01111/candidate_r1/out/LATEST-COMPLETE-50m.npz") as data:
    candidate = (data["bedrock_m"] + data["cover_m"])[474:675, 239:440][::-1]
with np.load(out.parent / "canyon_references/grand-50m.npz") as data:
    reference = data["z"].astype(float)
assert candidate.shape == reference.shape == (201, 201)
assert np.isfinite(reference).all() and np.isfinite(candidate).all()

def relief(z, light):
    south, east = np.gradient(z, 50, 50)
    brightness = (0.70710678 + 0.5 * south + light * 0.5 * east) / np.sqrt(1 + south**2 + east**2)
    return Image.fromarray((255 * np.clip(brightness, 0, 1)).astype("uint8"))

large_candidate = gaussian_filter(candidate.astype(float), 5)
large_reference = gaussian_filter(reference, 5)
study = [candidate, large_candidate + (reference - large_reference),
         large_reference + (candidate - large_candidate), reference]
labels = ["C-011", "C-011 broad / Grand fine", "Grand broad / C-011 fine", "Grand Canyon"]
canvas = Image.new("RGB", (1160, 648), "white")
draw = ImageDraw.Draw(canvas)
font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 19)
for row, light in enumerate((1, -1)):
    y = row * 323
    draw.text((10, y), "Northwest light" if row == 0 else "Northeast light", font=font, fill="black")
    for i, (label, z) in enumerate(zip(labels, study)):
        x = 10 + i * 288
        draw.text((x, y + 27), label, font=font, fill="black")
        canvas.paste(relief(z, light).resize((263, 263), Image.Resampling.NEAREST), (x, y + 53))
canvas.save(out / "massing-and-detail.png")
