"""Why does ET-F2 have 202,020 stray diff px outside the panel rectangle? Investigate before trusting the
extraction: real off-panel marks (a note, a stray pen stroke) vs. a broad non-ink difference (recompression /
antialiasing drift) between the pristine and marked files."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import extract_strokes as ES

RETURNS = RET / "returns_v1"
reg = json.loads((RETURNS / "REGISTRY_merged.json").read_text(encoding="utf-8"))
entry = next(e for e in reg if e["id"] == "ET-F2")
nb = entry["native_bbox"]; up = entry["upsample"]
panel_bbox = dict(x0=170, y0=480, w=int(round(nb["w"] * up)), h=int(round(nb["h"] * up)))
print("panel_bbox", panel_bbox, "image_size", entry["image_size"])

pristine = RETURNS / entry["file"]
painted = RETURNS / "PLATE_FJ_ET-F2 Marked.png"
mine = np.array(Image.open(pristine).convert("RGB"))
auth_rgb = np.array(Image.open(painted).convert("RGB"))
print("shapes", mine.shape, auth_rgb.shape)
diff = np.any(mine != auth_rgb, axis=2)
x0, y0, w, h = panel_bbox["x0"], panel_bbox["y0"], panel_bbox["w"], panel_bbox["h"]
outside = diff.copy()
outside[y0:y0 + h, x0:x0 + w] = False
print("total diff px:", int(diff.sum()), "outside panel:", int(outside.sum()))

ys, xs = np.nonzero(outside)
print("outside bbox: y", ys.min(), ys.max(), "x", xs.min(), xs.max())
# magnitude of difference where it differs (antialiasing/recompression noise tends to be SMALL per-channel deltas)
delta = np.abs(mine.astype(int) - auth_rgb.astype(int)).max(axis=2)
outside_delta = delta[outside]
print("outside diff magnitude: mean=%.1f median=%.1f p90=%.1f max=%.1f" % (
    outside_delta.mean(), np.median(outside_delta), np.percentile(outside_delta, 90), outside_delta.max()))
print("count with delta>=30 (clearly visible):", int((outside_delta >= 30).sum()))
print("count with delta<10 (near-imperceptible):", int((outside_delta < 10).sum()))

# where are these pixels concentrated? row/col histograms (coarse)
row_hist, _ = np.histogram(ys, bins=20)
col_hist, _ = np.histogram(xs, bins=20)
print("row distribution (20 bins, 0=top):", row_hist.tolist())
print("col distribution (20 bins, 0=left):", col_hist.tolist())

# save a visualization: mark outside-diff pixels in magenta on the full painted image, downscaled
vis = auth_rgb.copy()
vis[outside] = [255, 0, 255]
Image.fromarray(vis).resize((vis.shape[1] // 3, vis.shape[0] // 3)).save(str(RET / "code" / "ET-F2_stray_vis.png"))
print("saved ET-F2_stray_vis.png")
