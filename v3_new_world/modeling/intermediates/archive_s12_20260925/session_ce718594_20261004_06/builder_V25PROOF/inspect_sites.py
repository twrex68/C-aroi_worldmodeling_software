"""[builder_V25PROOF, read-only] Inspect the four R129 site stamp components on Altruesia's partition
(same comp labelling as lib_moat_v1.stamp_components, min_px=20) to get exact bboxes and inter-site
distances, so the window proof can pick window boxes that are large enough to hold the moat detector's
20 km collar + 25 km pad around each stamp, while deciding whether rows 7/8 (islands 25033/25032) can
share one window per the brief ("can share a window if close").

Writes site_windows.json in this workspace. Reads only rf1 (partition) -- no writes outside this dir.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_D47")
import lib_moat_v1 as M  # noqa: E402

SLUG = "alturasia"
PART = "partition_20260924_v17d_alturasia"
SITES = json.loads(Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_D47\site_measurements.json").read_text())

part = np.load(M.RF / PART / f"{SLUG}_partition.npz", allow_pickle=True)
cls = part["cls"]
dy, dx = M.mean_step_km(SLUG)
print("sheet shape", cls.shape, "dy,dx km/px", dy, dx)
lab, keep_ids = M.stamp_components(cls, min_px=20)

out = {}
for s in SITES:
    comp_id = s["comp_id"]
    ys, xs = np.nonzero(lab == comp_id)
    y0, y1, x0, x1 = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
    out[s["row"]] = dict(row=s["row"], name=s["name"], comp_id=comp_id, yx=[s["y"], s["x"]],
                          bbox_y0y1x0x1=[y0, y1, x0, x1], size_px=int(ys.size),
                          height_px=y1 - y0 + 1, width_px=x1 - x0 + 1,
                          height_km=round((y1 - y0 + 1) * dy, 1), width_km=round((x1 - x0 + 1) * dx, 1))

print(json.dumps(out, indent=1))

# distance between row7 (comp16) and row8 (comp19) bboxes
b7 = out[7]["bbox_y0y1x0x1"]; b8 = out[8]["bbox_y0y1x0x1"]
# gap in x (positive = separated)
gap_x_px = max(b7[2], b8[2]) - min(b7[3], b8[3]) if (b7[2] > b8[3] or b8[2] > b7[3]) else -1
gap_y_px = max(b7[0], b8[0]) - min(b7[1], b8[1]) if (b7[0] > b8[1] or b8[0] > b7[1]) else -1
print("row7/row8 bbox gap_x_px", gap_x_px, "gap_y_px", gap_y_px)
print("row7/row8 combined bbox would be y", min(b7[0], b8[0]), max(b7[1], b8[1]), "x", min(b7[2], b8[2]), max(b7[3], b8[3]))
combined_h = max(b7[1], b8[1]) - min(b7[0], b8[0]) + 1
combined_w = max(b7[3], b8[3]) - min(b7[2], b8[2]) + 1
print("combined h,w px", combined_h, combined_w, "-> km", round(combined_h * dy, 1), round(combined_w * dx, 1))

Path("site_windows.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
