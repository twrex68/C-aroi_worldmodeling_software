"""For each of the 34 remaining (fjord-corrected) flagged trunks, search ALL other authored features (trunks AND
branches) for an endpoint within a small radius (<= 8 km, i.e. a plausible 'same break, other half' distance) of
the flagged trunk's own far endpoint. If none exists, there is no orphaned continuation sitting in the extracted
data -- i.e. no evidence of a genuine break-and-reconnect opportunity, as opposed to a stroke that simply ends
there (whether by authored intent or because the plate's marking scope stopped at that boundary)."""
import json
from pathlib import Path

import numpy as np

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")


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
step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
authored = [f for f in control["features"] if f.get("tier") == "authored_stroke"]
by_id = {f["id"]: f for f in control["features"]}

# every authored endpoint, as an array, with owning feature id
all_pts = []
for f in authored:
    poly = f["centreline_native"]
    all_pts.append((poly[0]["y"], poly[0]["x"], f["id"], "p0"))
    all_pts.append((poly[-1]["y"], poly[-1]["x"], f["id"], "p1"))
pts_arr = np.array([(p[0], p[1]) for p in all_pts])

fj = json.loads((RET / "code" / "r137_fjordfix_result.json").read_text(encoding="utf-8"))
remaining = fj["LP"]["still_flagged"]

RADIUS_KM = 8.0
found_orphans = 0
no_orphan = 0
details = []
for fid, dmin in remaining:
    f = by_id[fid]
    poly = f["centreline_native"]
    own_children = {g["id"] for g in authored if g.get("joins") == fid}
    for which, pt in (("p0", poly[0]), ("p1", poly[-1])):
        d = np.hypot(pts_arr[:, 0] - pt["y"], pts_arr[:, 1] - pt["x"]) * step_km
        # exclude the point itself and its OWN attached tributaries (joins==fid) -- those are legitimate, not orphans
        close = [(all_pts[i][2], all_pts[i][3], round(d[i], 2)) for i in np.argsort(d)[:8]
                 if all_pts[i][2] != fid and all_pts[i][2] not in own_children and d[i] <= RADIUS_KM]
        if close:
            found_orphans += 1
            details.append((fid, which, close))
        else:
            no_orphan += 1

print(f"endpoints (of the 34 remaining trunks, both ends checked) with an orphan candidate within {RADIUS_KM}km: {found_orphans}")
print(f"endpoints with NO nearby candidate at all: {no_orphan}")
for d in details[:20]:
    print(" ", d)
