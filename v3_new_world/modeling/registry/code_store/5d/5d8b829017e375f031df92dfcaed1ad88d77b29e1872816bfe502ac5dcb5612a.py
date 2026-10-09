"""Agent K (v4): THE TITHA SHIELD AGAINST THE BIG ISLAND AT 2-40 km -- the Stage A instruments (c1_dem_anchors_v1.metrics:
band RMS 2-6 / 3-6 / 6-15 / 15-40 km, local relief, valley spacing, HI) and the incision measure, on the same masks of the plan,
Stage D and the final surface, beside ETOPO 2022 30" resampled to 1 km: the Big Island core (land >= 5 km from the sea), Mauna
Loa's edifice (within 35 km of its summit) and Mauna Kea's (within 25 km). Titha's masks: the main shield (zones 10 + 11), the
second shield (17), and, scaled to Mauna Loa's share of its shield, the main shield's inner disc (within 55 km of the summit:
Titha's 90 km shield x Mauna Loa's ~35 / 60 km).
    python k60_shield_compare.py <partition dir> <plan npy> <stage D npy> <final npy> <out json>"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(os.environ.get("CEAROI_PROJECT", r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"))
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import c1_dem_anchors_v1 as DA  # noqa: E402

PART, ZP, ZD, ZF, OUTJ = (Path(v) for v in sys.argv[1:6])
SLUG = "farhold_group"
WIN = PROJECT / "v3_new_world/modeling/intermediates/rf1/etopo2022_windows_20260924_v1"


def measure(z, land, mask, name):
    outl = ~land
    outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
    m = DA.metrics(z.astype(np.float64), 1.0, mask, land, outl)
    yy, xx = np.mgrid[-3:4, -3:4]
    clo = ndimage.grey_closing(np.where(land, z, 0.0), footprint=(yy ** 2 + xx ** 2) <= 9)
    inc = np.maximum(clo - z, 0.0)
    hi = mask & (z >= 200.0)
    m["uncut_share_ge200m"] = round(float((inc[hi] < 30.0).mean()), 3) if hi.any() else None
    m["incision_p90_max_m"] = [round(float(np.percentile(inc[mask], 90)), 1), round(float(inc[mask].max()), 1)] if mask.any() else None
    m["mask"] = name
    return {k: m[k] for k in ("mask", "n_cells", "band_rms_m", "local_relief_10km_m", "valley_spacing_km", "hypsometric_integral", "uncut_share_ge200m", "incision_p90_max_m") if k in m}


P = np.load(PART / f"{SLUG}_partition.npz")
rep = json.loads((PART / f"{SLUG}_partition.json").read_text(encoding="utf-8"))["islands"]["W-ISL-01"]
y0, y1, x0, x1 = rep["window_yxyx"]
sl = (slice(y0, y1), slice(x0, x1))
land = P["cls"][sl] > 0; zone = P["zone"][sl]
core = land & (ndimage.distance_transform_edt(land) >= 5)
sy, sx = rep["summit_rc_frame"][0] - y0, rep["summit_rc_frame"][1] - x0
Y, X = np.mgrid[0:land.shape[0], 0:land.shape[1]]
r = np.hypot(Y - sy, X - sx)
masks = {"main shield (zones 10, 11)": core & np.isin(zone, (10, 11)),
         "main shield inner disc (r <= 55 km)": core & (r <= 55.0),
         "second shield (zone 17)": core & (zone == 17)}
out = dict(titha={}, earth={})
for lab, path in (("plan", ZP), ("stage_d", ZD), ("final", ZF)):
    z = np.load(path, mmap_mode="r")[sl].astype(np.float64)
    out["titha"][lab] = {k: measure(z, land, m, k) for k, m in masks.items() if m.sum() >= 50}
d = np.load(WIN / "hawaii_big_island.npz")
latc = float(np.mean(d["lat"]))
zb = np.maximum(DA.resample(d["z"], latc, 1.0), 0.0)
lb = zb > 0
ns = DA.CELL_DEG * DA.KM_PER_DEG_EARTH; ew = ns * np.cos(np.radians(latc))
dlat = abs(float(d["lat"][1] - d["lat"][0])); dlon = abs(float(d["lon"][1] - d["lon"][0]))


def b_peak(la, lo, rad=6):
    rr = int(round((float(d["lat"][0]) - la) / dlat * ns)); cc = int(round((lo - float(d["lon"][0])) / dlon * ew))
    sub = zb[rr - rad:rr + rad + 1, cc - rad:cc + rad + 1]
    k = np.unravel_index(int(np.argmax(sub)), sub.shape)
    return rr - rad + k[0], cc - rad + k[1]


ml = b_peak(19.475, -155.608); mk = b_peak(19.82, -155.47)
YB, XB = np.mgrid[0:zb.shape[0], 0:zb.shape[1]]
cb = lb & (ndimage.distance_transform_edt(lb) >= 5)
edge = np.zeros_like(lb); edge[15:-15, 15:-15] = True
out["earth"] = {"Big Island core": measure(zb, lb, cb & edge, "Big Island core"),
                "Mauna Loa (r <= 35 km)": measure(zb, lb, cb & (np.hypot(YB - ml[0], XB - ml[1]) <= 35.0), "Mauna Loa (r <= 35 km)"),
                "Mauna Kea (r <= 25 km)": measure(zb, lb, cb & (np.hypot(YB - mk[0], XB - mk[1]) <= 25.0), "Mauna Kea (r <= 25 km)")}
OUTJ.write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")


def s(m):
    b = m["band_rms_m"]
    return (f"{m['n_cells']:>6} km2 | RMS 2-6 {b['2-6km']:5.0f} 3-6 {b['3-6km']:5.0f} 6-15 {b['6-15km']:5.0f} 15-40 {b['15-40km']:5.0f} | "
            f"relief10 {m['local_relief_10km_m']['median']:5.0f} | vs {m['valley_spacing_km']} | HI {m['hypsometric_integral']:.2f} | uncut {m['uncut_share_ge200m']} | inc p90/max {m['incision_p90_max_m']}")


for lab in ("plan", "stage_d", "final"):
    for k, m in out["titha"][lab].items():
        print(f"TITHA {lab:8s} {k:38s}", s(m))
for k, m in out["earth"].items():
    print(f"EARTH          {k:38s}", s(m))
