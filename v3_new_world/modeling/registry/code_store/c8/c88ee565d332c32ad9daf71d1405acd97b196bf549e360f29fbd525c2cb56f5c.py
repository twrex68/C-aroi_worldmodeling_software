"""agent C: how the LP-R03 range cells in the LP window changed between the reference (v14 field) and v16 driver runs --
per class (range 4, margin 11, hill 6, lone 5) in the Stage D domain of both runs: mean change, |change| p50 / p90 / max,
mean / p99 height of each run; the domain grouping (tiles, groups) and the per-range rescale records of both reports."""
import json
from pathlib import Path

import numpy as np

AC = Path(__file__).resolve().parent
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
y0, x0, h, w = 3600, 2650, 500, 500
sw = (slice(y0, y0 + h), slice(x0, x0 + w))
cls = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")["cls"][sw]
r = {k: dict(z=np.load(AC / d / "lp_lem.npy").astype(np.float64), dom=np.load(AC / d / "lp_lem_domain.npy"), rep=json.loads((AC / d / "report.json").read_text(encoding="utf-8")))
     for k, d in (("ref", "lem_lp_ref_w2"), ("v16", "lem_lp_v16_w2"))}
out = dict(window=[y0, x0, h, w], by_class={})
both = r["ref"]["dom"] & r["v16"]["dom"]
for c, nm in ((4, "range"), (11, "margin"), (6, "hill"), (5, "lone")):
    m = both & (cls == c)
    if not m.any():
        continue
    d = r["v16"]["z"][m] - r["ref"]["z"][m]
    out["by_class"][nm] = dict(px=int(m.sum()), mean_change_m=round(float(d.mean()), 1), abs_change_p50_p90_max_m=[round(float(v), 1) for v in np.percentile(np.abs(d), (50, 90, 100))],
                               ref_mean_p99_m=[round(float(r["ref"]["z"][m].mean()), 1), round(float(np.percentile(r["ref"]["z"][m], 99)), 1)],
                               v16_mean_p99_m=[round(float(r["v16"]["z"][m].mean()), 1), round(float(np.percentile(r["v16"]["z"][m], 99)), 1)],
                               bit_exact_px=int((d == 0).sum()))
for k in r:
    R = r[k]["rep"]
    out[k] = dict(domain_px=R["domain_px"], groups=R["groups"], tiles=R["tiles"], steps=R["steps"], rescale=R["rescale"], margin_rescale=R["margin_rescale"],
                  range_mean_m=R.get("range_mean_m"), at_ceiling=R.get("at_ceiling"))
(AC / "w2_lp_range_change.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out["by_class"], indent=0))
for k in r:
    print(k, {kk: out[k][kk] for kk in ("domain_px", "groups", "tiles", "steps", "range_mean_m", "margin_rescale")}, out[k]["rescale"])
