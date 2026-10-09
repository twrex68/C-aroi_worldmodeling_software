"""R137: map the FULL course of the NE lake1-to-sea narrows (not just the single closest point), and find which
authored strokes sit near it (the channel-bank candidates)."""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")

part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
cls = part["cls"]
lake_id_arr = part["lake_id"]
lake1 = lake_id_arr == 1
ocean = cls == 0
H, W = cls.shape

ocean_dist = ndimage.distance_transform_edt(~ocean)
ys, xs = np.nonzero(lake1)
d = ocean_dist[ys, xs]
# every lake1 pixel within 15px (~30km) of ocean -- the "narrows zone"
close = d <= 15
cys, cxs = ys[close], xs[close]
print(f"lake1 pixels within 15px (~{15*2.0:.0f}km) of ocean: {close.sum()}")
if close.sum():
    print("narrows-zone bbox: y", cys.min(), cys.max(), "x", cxs.min(), cxs.max())
    print("narrows-zone centroid:", cys.mean(), cxs.mean())

# cluster the narrows-zone pixels to see if it's one tight spot or several
if close.sum() > 1:
    pts = np.stack([cys, cxs], 1)
    lab_img = np.zeros((H, W), bool)
    lab_img[cys, cxs] = True
    lab_img_dil = ndimage.binary_dilation(lab_img, iterations=5)
    lab, n = ndimage.label(lab_img_dil, structure=np.ones((3, 3), int))
    print(f"narrows zone forms {n} distinct cluster(s) (dilated 5px to merge near-adjacent groups)")
    for i in range(1, n + 1):
        m = lab == i
        yy, xx = np.nonzero(m & lab_img)
        if len(yy) == 0:
            continue
        print(f"  cluster {i}: {len(yy)} px, y={yy.min()}-{yy.max()}, x={xx.min()}-{xx.max()}, centroid=({yy.mean():.0f},{xx.mean():.0f})")

step_km = 2.0446  # LP mean step, from the control
print(f"\nnarrows zone extent: {(cys.max()-cys.min())*step_km:.1f} km (N-S) x {(cxs.max()-cxs.min())*step_km:.1f} km (E-W)")


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


control = robust_load(RET / "controls" / "control_LPF-b1_full.json")
authored = [f for f in control["features"] if f.get("tier") == "authored_stroke"]
cy, cx = cys.mean(), cxs.mean()
nearby = []
for f in authored:
    poly = f["centreline_native"]
    p0, p1 = poly[0], poly[-1]
    d0 = np.hypot(p0["y"] - cy, p0["x"] - cx) * step_km
    d1 = np.hypot(p1["y"] - cy, p1["x"] - cx) * step_km
    dmin = min(d0, d1)
    if dmin <= 60:  # within 60km of the narrows centroid
        nearby.append((f["id"], f["kind"], round(dmin, 1), round(d0, 1), round(d1, 1)))
nearby.sort(key=lambda r: r[2])
print(f"\nauthored strokes within 60km of the narrows centroid: {len(nearby)}")
for r in nearby[:40]:
    print(" ", r)

out = dict(narrows_zone_px=int(close.sum()), bbox=dict(y0=int(cys.min()), y1=int(cys.max()), x0=int(cxs.min()), x1=int(cxs.max())),
           centroid=[float(cy), float(cx)], extent_km_ns=float((cys.max()-cys.min())*step_km),
           extent_km_ew=float((cxs.max()-cxs.min())*step_km), nearby_authored=nearby)
(RET / "code" / "r137_outlet_result.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
