"""R137-2 item 5: audit for the break-and-duplicate-trunk signature generically -- any two DIFFERENT trunks (not
parent/child) whose endpoints sit within a few km of each other. Run on KT (0 far-flags, but breaks could still
hide as two short, separately-extracted trunks near shore) and, for completeness, cross-check all of LP's trunks
too (not just the 34 remaining flagged ones)."""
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


def audit(name, control_path, thresh_km=3.0):
    control = robust_load(control_path)
    step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
    trunks = [f for f in control["features"] if f["kind"] == "trunk_valley"]
    pts = []
    for t in trunks:
        poly = t["centreline_native"]
        pts.append((poly[0]["y"], poly[0]["x"], t["id"], "p0"))
        pts.append((poly[-1]["y"], poly[-1]["x"], t["id"], "p1"))
    arr = np.array([(p[0], p[1]) for p in pts])
    n = len(pts)
    suspects = []
    for i in range(n):
        d = np.hypot(arr[:, 0] - arr[i, 0], arr[:, 1] - arr[i, 1]) * step_km
        for j in range(i + 1, n):
            if pts[i][2] == pts[j][2]:
                continue  # same trunk's own two ends
            if d[j] <= thresh_km:
                suspects.append((pts[i][2], pts[i][3], pts[j][2], pts[j][3], round(d[j], 2)))
    print(f"[{name}] trunk pairs (different trunks) with an endpoint within {thresh_km}km of each other: {len(suspects)}")
    for s in suspects[:20]:
        print(" ", s)
    return suspects


kt_suspects = audit("KT", RET / "controls" / "control_KTF-b1_full.json", thresh_km=3.0)
lp_suspects = audit("LP", RET / "controls" / "control_LPF-b1_full.json", thresh_km=3.0)
(RET / "code" / "r137_duplicate_trunk_audit.json").write_text(
    json.dumps(dict(KT=kt_suspects, LP=lp_suspects), indent=1), encoding="utf-8")
