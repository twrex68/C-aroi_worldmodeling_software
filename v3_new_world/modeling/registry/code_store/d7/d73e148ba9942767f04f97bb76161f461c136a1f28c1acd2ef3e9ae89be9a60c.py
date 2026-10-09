"""Agent K: the six bodies' along/cross-track positions about farhold_track v3's FINAL fitted great circle (SVD pole of
Titha + the 14 principal-limb members; the v3 method exactly, with R = 10,512.07 km), beside the 041.9 deg circle.
Read-only; prints and writes agent_K/k11_track_fitpole.json."""
import json
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_metric_v1 as M  # noqa: E402

OUT = Path(__file__).resolve().parent
TRK = json.loads((PROJECT / "v3_new_world/modeling/intermediates/rf1/farhold_track_20260921_v3.json").read_text(encoding="utf-8"))
K03 = json.loads((OUT / "k03_identify.json").read_text(encoding="utf-8"))


def unit(lat, lon):
    p, l = np.radians(lat), np.radians(lon)
    return np.array([np.cos(p) * np.cos(l), np.cos(p) * np.sin(l), np.sin(p)])


t = TRK["titha"]
tv = unit(t["lat"], t["lon"])
limb_ids = {m["id"] for m in TRK["principal_limb"]["order_outward"]}
mem = [m for m in TRK["members"] if m["id"] in limb_ids]
_, _, vt = np.linalg.svd(np.asarray([tv] + [unit(m["lat"], m["lon"]) for m in mem]))
pole = vt[-1] / np.linalg.norm(vt[-1])
ref = np.cross(pole, tv); ref /= np.linalg.norm(ref)
# sign: the limb positive
s = np.sign(np.mean([np.arctan2(np.dot(unit(m["lat"], m["lon"]), ref), np.dot(unit(m["lat"], m["lon"]), tv)) for m in mem]))
ref *= s
# the circle's bearing at Titha
north = np.array([-np.sin(np.radians(t["lat"])) * np.cos(np.radians(t["lon"])),
                  -np.sin(np.radians(t["lat"])) * np.sin(np.radians(t["lon"])), np.cos(np.radians(t["lat"]))])
east = np.array([-np.sin(np.radians(t["lon"])), np.cos(np.radians(t["lon"])), 0.0])
brg = float(np.degrees(np.arctan2(np.dot(ref, east), np.dot(ref, north)))) % 360
out = dict(fit_bearing_at_titha_deg=round(brg, 2), radius_km=M.RADIUS_KM, rows={})
pts = {b["id"]: b["centroid_art"] for b in K03["bodies"] if b["id"] != "W-ISL-04"}
pts["W-ISL-03 (N lobe, stitch)"] = [-1.18, 8.645]
pts["W-ISL-04 (S lobe, stitch)"] = [-3.03, 8.294]
for k, (la, lo) in pts.items():
    v = unit(la, lo)
    xt = float(np.arcsin(np.clip(np.dot(v, pole), -1, 1))) * M.RADIUS_KM
    at = float(np.arctan2(np.dot(v, ref), np.dot(v, tv))) * M.RADIUS_KM
    out["rows"][k] = dict(along_km=round(at), cross_km=round(xt))
print(json.dumps(out, indent=1))
(OUT / "k11_track_fitpole.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
