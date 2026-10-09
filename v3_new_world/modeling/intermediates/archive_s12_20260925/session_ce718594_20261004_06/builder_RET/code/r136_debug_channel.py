import json
from pathlib import Path

import numpy as np
from scipy import ndimage

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
CONTROLS = RET / "controls"

part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
cls = part["cls"]
lake_id_arr = part["lake_id"]

ch_mask = cls == 3
ch_lab, ch_n = ndimage.label(ch_mask, structure=np.ones((3, 3), int))
sizes = ndimage.sum(np.ones_like(ch_lab), ch_lab, index=np.arange(1, ch_n + 1))
real_channel_id = int(np.argmax(sizes)) + 1
channel_mask = ch_lab == real_channel_id
channel_dist = ndimage.distance_transform_edt(~channel_mask).astype(np.float32)

lake_dist = {}
for lid in range(1, 6):
    m = lake_id_arr == lid
    lake_dist[lid] = ndimage.distance_transform_edt(~m).astype(np.float32)

control = json.loads((CONTROLS / "control_LPF-b1_full.json").read_text(encoding="utf-8"))
step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
authored = [f for f in control["features"] if f.get("tier") == "authored_stroke"]

H, W = cls.shape
best_ch = (np.inf, None, None)
best_lake = {lid: (np.inf, None, None) for lid in range(1, 6)}
for f in authored:
    poly = f["centreline_native"]
    for which, pt in (("start", poly[0]), ("end", poly[-1])):
        py, pxx = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
        dch = float(channel_dist[py, pxx]) * step_km
        if dch < best_ch[0]:
            best_ch = (dch, f["id"], which)
        for lid in range(1, 6):
            dl = float(lake_dist[lid][py, pxx]) * step_km
            if dl < best_lake[lid][0]:
                best_lake[lid] = (dl, f["id"], which)

print("closest authored endpoint to the REAL channel component:", best_ch, "km")
for lid in range(1, 6):
    print(f"closest authored endpoint to lake {lid}:", best_lake[lid], "km")

# also: what IS adjacent to the channel? sample a ring around it to see what partition classes border it
ys, xs = np.nonzero(channel_mask)
cy0, cy1, cx0, cx1 = ys.min() - 5, ys.max() + 5, xs.min() - 5, xs.max() + 5
sub = cls[cy0:cy1, cx0:cx1]
vals, counts = np.unique(sub, return_counts=True)
print("classes in the channel's immediate neighbourhood (+-5px box):", dict(zip(vals.tolist(), counts.tolist())))

# control's own window (where authored strokes actually live)
win = control["window"]
print("control window:", win, " channel y/x range:", ys.min(), ys.max(), xs.min(), xs.max())
