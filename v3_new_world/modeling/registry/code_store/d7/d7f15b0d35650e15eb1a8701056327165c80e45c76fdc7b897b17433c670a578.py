"""agent_G2 (read-only): quick W1 measures for a list of runs: at-ceiling (report), interior range-cell bands over the alps
anchor (0.5 km scale), the main component's hypsometry and near-base share, the range|margin seam p50/p90."""
import json
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS))
import cearoi_f5_metrics_v1 as F5  # noqa: E402
RF = SCRIPTS.parent / "intermediates/rf1"
ALPS = {"2-6km": 139.73, "6-15km": 185.63, "15-40km": 196.27}
B = ((2, 6), (6, 15), (15, 40))
for p in sys.argv[1:]:
    lab, d = p.rsplit("=", 1); d = Path(d)
    rep = json.loads((d / "report.json").read_text(encoding="utf-8"))
    y0, x0, h, w = rep["window"]
    z = np.load(d / "kal_torith_lem.npy").astype(np.float64); dom = np.load(d / "kal_torith_lem_domain.npy")
    cls = np.load(RF / rep["partition"] / "kal_torith_partition.npz")["cls"][y0:y0 + h, x0:x0 + w]
    m = dom & (cls == 4); inner = np.zeros_like(m); bd = 60; inner[bd:-bd, bd:-bd] = True
    b = F5.band_rms(z, 0.7279, B, m & inner)
    lr, _ = ndimage.label(cls == 4, np.ones((3, 3), bool))
    big = sorted([r for r in rep["rescale"] if r.get("px", 0) >= 1000], key=lambda r: -r["px"])[0]
    mm = (lr == big["comp"]) & dom
    hy = (z[mm].mean() - big["base"]) / (big["envelope"] - big["base"]); nb = float((z[mm] < big["base"] + 50).mean())
    kind = np.where(~dom, 0, np.where(cls == 4, 4, np.where(cls == 11, 11, 9)))
    dd = []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        s_ = ((kind[sa] == 4) & (kind[sb] == 11)) | ((kind[sa] == 11) & (kind[sb] == 4)); dd.append(np.abs(z[sa] - z[sb])[s_])
    dd = np.concatenate(dd)
    atc = rep.get("at_ceiling") or []; px = sum(r["px"] for r in atc)
    r5 = ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)
    print(f"{lab:28s} atc {sum(r['px'] * r['at_ceiling_share'] for r in atc) / max(px, 1):.4f} bands/alps " +
          "/".join(f"{b[k] / ALPS[k]:.2f}" for k in b) + f" ({b['2-6km']:.0f} m) hyps {hy:.3f} nearbase {nb:.3f} seam p50/p90 {np.percentile(dd, 50):.0f}/{np.percentile(dd, 90):.0f}"
          f" smooth {float((r5[m] < 10).mean()):.4f} mean {z[m].mean():.0f}", flush=True)
