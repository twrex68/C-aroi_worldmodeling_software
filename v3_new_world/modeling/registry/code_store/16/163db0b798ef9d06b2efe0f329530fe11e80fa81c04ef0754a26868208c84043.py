"""Print the v31 part-2 (hill regions) rows and make hillshade crops of the named regions from the final surface.
usage: python v31_part2.py <slug> <tag> <out_png> <region1> [<region2> ...]"""
import json, sys, numpy as np
from PIL import Image, ImageDraw
slug, tag, out = sys.argv[1], sys.argv[2], sys.argv[3]; regs = sys.argv[4:]
R = "intermediates/rf1/"
rep = json.load(open(R + f"mountain_lem_{tag}_{slug}/report.json", encoding="utf-8"))
b = rep["small_cell_case_v31"]
p2 = b.get("part2") or {}
print("part2 keys:", list(p2.keys()) if isinstance(p2, dict) else type(p2))
print(json.dumps(p2, default=str)[:3000])
p1 = b["part1"]
print("\npart1 rows (top 6 by px):")
for r in sorted(p1["rows"], key=lambda r: -r["px"])[:6]:
    print("  ", json.dumps(r, default=str)[:330])
ut = json.load(open(R + f"uplift_field_{tag}_{slug}/{slug}_uplift_table.json", encoding="utf-8"))
rows = {r["region"]: r for r in ut["uplands_v9"]["regions_v16"]["regions"]}
z = np.load(R + f"drainage_integrity_{tag}_{slug}/{slug}_elev_integrity.npy", mmap_mode="r")
zd = np.load(R + f"mountain_lem_{tag}_{slug}/{slug}_lem.npy", mmap_mode="r")
def hs(a, step_km):
    a = a.astype(np.float64); gy, gx = np.gradient(a, step_km * 1000.0)
    az, el = np.deg2rad(315.0), np.deg2rad(45.0)
    sl = np.arctan(np.hypot(gx, gy)); asp = np.arctan2(-gx, gy)
    v = np.sin(el) * np.cos(sl) + np.cos(el) * np.sin(sl) * np.cos(az - asp)
    return np.clip(v, 0, 1)
step = float(rep.get("step_km", 0.55))
panels = []
for name in regs:
    r = rows[name]; y0, y1, x0, x1 = r["bbox_yyxx"]
    cy, cx = (y0 + y1) // 2, (x0 + x1) // 2; h = min(600, y1 - y0); w = min(600, x1 - x0)
    ys, xs = slice(cy - h // 2, cy + h // 2), slice(cx - w // 2, cx + w // 2)
    for lab, arr in (("Stage D", zd), ("final", z)):
        crop = np.asarray(arr[ys, xs]); im = (hs(crop, step) * 255).astype(np.uint8)
        pil = Image.fromarray(im).convert("RGB"); d = ImageDraw.Draw(pil)
        d.text((4, 4), f"{name} {r['kind']} {lab} y{ys.start} x{xs.start} {h}x{w} cells ({h*step:.0f}x{w*step:.0f} km) relief p50 {np.percentile(crop,50):.0f} m", fill=(255, 0, 0))
        panels.append(pil)
    print(name, r["kind"], "bbox", r["bbox_yyxx"], "cells", r["cells"], "mean rise", r.get("mean_rise_m_p10_50_90"), "peak rise", r.get("peak_rise_m_p10_50_90_max"))
W = sum(p.width for p in panels); H = max(p.height for p in panels)
sheet = Image.new("RGB", (W, H), (240, 240, 240)); x = 0
for p in panels:
    sheet.paste(p, (x, 0)); x += p.width
sheet.save(out); print("wrote", out, sheet.size)
