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


for name, path in [("LP", RET / "controls" / "control_LPF-b1_full.json"), ("KT", RET / "controls" / "control_KTF-b1_full.json")]:
    control = robust_load(path)
    feats = control["features"]
    primaries = [f["r136_2c"] for f in feats if f.get("r136_2c", {}).get("role") == "primary"]
    branches = [f["r136_2c"] for f in feats if f.get("r136_2c", {}).get("role") == "branch"]
    widths = [p["mouth_width_km"] for p in primaries]
    depths_p = [p["mouth_depth_below_receiving_m"] for p in primaries]
    depths_b = [b["mouth_depth_below_receiving_m"] for b in branches]
    ranks = [p["drainage_rank"] for p in primaries]
    print(f"=== {name} ===")
    print(f"primary mouth widths (km): n={len(widths)} min={min(widths):.2f} median={np.median(widths):.2f} max={max(widths):.2f}")
    print(f"primary mouth depths (m):  n={len(depths_p)} min={min(depths_p):.1f} median={np.median(depths_p):.1f} max={max(depths_p):.1f}")
    print(f"corr(rank, width)={np.corrcoef(ranks, widths)[0,1]:.3f}  corr(rank, depth)={np.corrcoef(ranks, depths_p)[0,1]:.3f}")
    if depths_b:
        print(f"branch mouth depths (m) -- should be a CONTINUUM, not a spike at 100-125: "
              f"n={len(depths_b)} min={min(depths_b):.1f} p10={np.percentile(depths_b,10):.1f} "
              f"median={np.median(depths_b):.1f} p90={np.percentile(depths_b,90):.1f} max={max(depths_b):.1f}")
        hist, edges = np.histogram(depths_b, bins=10)
        print("  histogram:", list(zip([round(e,1) for e in edges[:-1]], hist.tolist())))
