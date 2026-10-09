"""Scratch (agent_I): zoom before / after / difference at a point (debug)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
PROJ = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling")
sys.path.insert(0, str(PROJ / "scripts"))
import l3_seam_grade_v1 as SG
slug, lem, outd, cy, cx, r = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
zi = np.load(PROJ / "intermediates/rf1" / lem / f"{slug}_lem.npy", mmap_mode="r")
zo = np.load(Path(outd) / f"{slug}_seam_graded.npy", mmap_mode="r")
sl = (slice(cy - r, cy + r), slice(cx - r, cx + r))
a = np.asarray(zi[sl], np.float64); b = np.asarray(zo[sl], np.float64)
dy, dx = float(sys.argv[7]), float(sys.argv[8])
ha = SG.hillshade(a, dy, dx, a <= 0, None); hb = SG.hillshade(b, dy, dx, a <= 0, None)
d = b - a; m = max(1.0, np.abs(d).max())
dc = np.stack([np.clip(0.5 + d / m / 2, 0, 1), np.full(d.shape, 0.5), np.clip(0.5 - d / m / 2, 0, 1)], -1)
dc = (dc * 255).astype(np.uint8)
im = np.concatenate([ha, np.full((ha.shape[0], 4, 3), 255, np.uint8), hb, np.full((ha.shape[0], 4, 3), 255, np.uint8), dc], 1)
k = max(1, 600 // im.shape[0])
im = np.repeat(np.repeat(im, k, 0), k, 1)
Image.fromarray(im).save(Path(__file__).with_name(f"zoom_{slug}_{cy}_{cx}.png"))
yy, xx = np.unravel_index(np.argmax(np.abs(d)), d.shape)
print("max |change|", round(float(m), 1), "at", cy - r + yy, cx - r + xx)
