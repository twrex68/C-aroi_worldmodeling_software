"""Agent K: which placed sheet's edge clips W-ISL-02 (south, lat ~ -10.72) and W-ISL-06 (east, lon ~ 17.60), and what
does that sheet draw beyond the cut? Read-only (NativeTransform of the registration refit; partition v17c LP).
Also: the clipped-edge lengths, measured on the art mask."""
import json
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_metric_v1 as M  # noqa: E402
import cearoi_native_geom_v1 as G  # noqa: E402

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFIT = RF / "c1/refit_drymatched_20260918"
OUT = Path(__file__).resolve().parent
TEN = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith", "kal_ushar", "karas_guran", "kethara", "lp",
       "maris", "sironia"]
res = dict(sheets={})
for slug in TEN:
    nt = G.NativeTransform.from_json(REFIT / slug / "candidate_transform.json")
    Hs, Ws = (int(v) for v in nt.source)
    cs = []
    for (y, x) in ((-0.5, -0.5), (-0.5, Ws - 0.5), (Hs - 0.5, -0.5), (Hs - 0.5, Ws - 0.5)):
        la, lo = nt.latlon(y, x)
        cs.append((float(la), float(lo)))
    res["sheets"][slug] = dict(corners_latlon=[[round(a, 3), round(b, 3)] for a, b in cs],
                               rotation=nt.t["rotation_deg"])
    print(slug, [(round(a, 2), round(b, 2)) for a, b in cs], "rot", nt.t["rotation_deg"])

# LP beyond W-ISL-06's cut: native cells of LP mapped into lat -2..-4.3, lon 17.0..18.6
nt = G.NativeTransform.from_json(REFIT / "lp" / "candidate_transform.json")
part = np.load(RF / "partition_20260924_v17c_lp/lp_partition.npz")
land = part["land_final"].astype(bool) if "land_final" in part.files else None
print("lp partition keys", part.files[:20])
Hs, Ws = land.shape
ys, xs = np.mgrid[0:Hs:4, 0:Ws:4]
la, lo = nt.latlon(ys.astype(float), xs.astype(float))
box = (la < -2.0) & (la > -4.3) & (lo > 17.0) & (lo < 18.6)
res["lp_cells_in_w06_box"] = int(box.sum())
res["lp_land_cells_in_w06_box"] = int(land[ys[box], xs[box]].sum()) if box.any() else 0
lo_min = float(lo.min())
res["lp_native_west_edge_lon_min"] = lo_min
print("LP native samples in the W-ISL-06 box:", box.sum(), "land:", res["lp_land_cells_in_w06_box"], "LP lon min",
      lo_min)
# art clip lengths
k = json.loads((OUT / "k03_identify.json").read_text(encoding="utf-8"))
for bid in ("W-ISL-02", "W-ISL-06"):
    m = np.load(OUT / f"mask_{bid}.npy")
    if bid == "W-ISL-02":
        n = int(m[-1].sum())
        res[f"{bid}_clip"] = dict(edge="south", art_px=n, km=round(n * 360 / 8192 * M.KM_PER_DEG
                                                                      * np.cos(np.radians(10.72)), 1),
                                  lat=round(k["bodies"][2]["bbox_latlon"]["lat_min"], 3))
    else:
        n = int(m[:, -1].sum())
        res[f"{bid}_clip"] = dict(edge="east", art_px=n, km=round(n * 168.75 / 3848 * M.KM_PER_DEG, 1),
                                  lon=round(k["bodies"][5]["bbox_latlon"]["lon_max"], 3))
    print(bid, res[f"{bid}_clip"])
(OUT / "k05_clip_edges.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
