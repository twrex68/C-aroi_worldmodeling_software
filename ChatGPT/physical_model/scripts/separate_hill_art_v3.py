"""Separate mountain and brown rough-country glyphs on any authoritative hill art.

Image-color heuristics only; no elevation or physical-extent inference. Review
both classes before using them to build physical terrain. No old masks loaded.
"""
import argparse
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from c1_registration_review_v1 import PROJECT, sha256
from audit_native_v1 import SHEETS

Image.MAX_IMAGE_PIXELS = None
ap = argparse.ArgumentParser()
ap.add_argument("--output", required=True, type=Path)
ap.add_argument("--slug", required=True, choices=list(SHEETS))
a = ap.parse_args()
a.output.mkdir(parents=True, exist_ok=False)
cv2.setNumThreads(1)
path = PROJECT / "Review" / SHEETS[a.slug][1]
rgb = np.asarray(Image.open(path).convert("RGB"))
r, g, b = [rgb[..., i].astype(np.int16) for i in range(3)]
water = b - r > 15
green = (g > r + 20) & (g > b + 30)
ink = ~water & ~green
white = (np.minimum(np.minimum(r, g), b) > 160) & ((np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)) < 40)
brown = (r > b + 25) & (g > b + 8) & (r > g) & (r < 215) & (r > 55) & (b < 125)
del r, g, b
closed = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
n, labels, stats, centers = cv2.connectedComponentsWithStats(closed, connectivity=8)
seeds = np.bincount(labels[white], minlength=n)
mountain_components = seeds >= 9
mountain_components[0] = False
mountain = mountain_components[labels]
support = cv2.dilate(mountain.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
hill_ink = brown & ~support & ~water
hc = cv2.morphologyEx(hill_ink.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
nh, hl, hs, _ = cv2.connectedComponentsWithStats(hc, connectivity=8)
keep = hs[:, 4] >= 200
keep[0] = False
hill = keep[hl]
np.save(a.output / "mountain_support.npy", support)
meta = {"producer": Path(__file__).name, "slug": a.slug, "author_ruling": "R3: hill art is authoritative for every continent; hill ink marks rough-country extent",
        "source": str(path), "source_sha256": sha256(path),
        "script_sha256": sha256(__file__), "native_shape": list(water.shape),
        "method": "Foreground excludes green fill and blue water; 5px closing joins glyph ink; mountain component has >=9 neutral bright pixels (minRGB>160, rangeRGB<40); 5px support dilation. Brown hills exclude mountain support, close5, area>=200px. No old base subtraction.",
        "status": "image segmentation proposal; visual review required", "mountain_components": int(mountain_components.sum()),
        "hill_components": int(keep.sum()), "mountain_support_px": int(support.sum()), "hill_px": int(hill.sum())}
np.savez_compressed(a.output / "glyph_classes.npz", mountain_support=support, hill=hill,
                    raw_brown=hill_ink, bright_seed=white, _meta=np.array(json.dumps(meta)))
(a.output / "report.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
groups=[{"component":int(i), "area_px":int(stats[i,4]), "bbox_xywh":stats[i,:4].tolist(),
         "centroid_xy":centers[i].tolist(), "bright_seed_px":int(seeds[i])}
        for i in np.flatnonzero(mountain_components)]
(a.output / "mountain_ink_groups.json").write_text(json.dumps({"_meta":"Connected ink groups, NOT individual stamps or peaks. Native pixel areas; physical scale pending registration.","groups":groups},indent=2),encoding="utf-8")
overlay = rgb.copy()
overlay[support] = (210, 40, 60)
overlay[hill] = (235, 170, 30)
out = Image.fromarray(overlay)
out.thumbnail((1400, 1800))
out.save(a.output / "glyph_class_review.jpg", quality=95)
# Native-resolution source/segmentation pairs: west island, NE mountains/hills,
# central mixed belt, southern mixed belt. Locations selected from art preview.
if a.slug=="ela_tarem":
    crops=(("west_island",370,1900),("northeast",3630,1100),("central",3540,3800),("south",3520,6680))
else:
    active=np.flatnonzero(mountain_components)
    active=active[np.argsort(stats[active,4])] if len(active) else active
    picks=active[[0,len(active)//2,-1]] if len(active) else []
    crops=[(f"mountain_{j}",int(centers[i,0]),int(centers[i,1])) for j,i in enumerate(picks)]
    hactive=np.flatnonzero(keep)
    if len(hactive):
        i=hactive[np.argmax(hs[hactive,4])]
        crops.append(("hill_group",int(hs[i,0]+hs[i,2]//2),int(hs[i,1]+hs[i,3]//2)))
for name, x, y in crops:
    box = (max(0, x-450), max(0, y-450), min(rgb.shape[1], x+450), min(rgb.shape[0], y+450))
    x0,y0,x1,y1=box
    Image.fromarray(np.concatenate([rgb[y0:y1,x0:x1], overlay[y0:y1,x0:x1]], axis=1)).save(a.output / f"{name}_native.png")
print(json.dumps(meta, indent=2))
