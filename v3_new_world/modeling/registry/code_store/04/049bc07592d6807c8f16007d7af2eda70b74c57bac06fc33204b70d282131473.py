"""agent_G2 (read-only): the height step across class boundaries in a Stage D output (4-neighbour pairs): range|margin,
margin|held, range|held, and inside the range and inside the margins for reference. p50 / p90 of |dz| (m).
    python seams.py label=dir ..."""
import json
import sys
from pathlib import Path
import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
for p in sys.argv[1:]:
    lab, d = p.rsplit("=", 1); d = Path(d)
    rep = json.loads((d / "report.json").read_text(encoding="utf-8"))
    y0, x0, h, w = rep["window"]
    z = np.load(d / "kal_torith_lem.npy").astype(np.float64); dom = np.load(d / "kal_torith_lem_domain.npy")
    cls = np.load(RF / rep["partition"] / "kal_torith_partition.npz")["cls"][y0:y0 + h, x0:x0 + w]
    kind = np.where(~dom, 0, np.where(cls == 4, 4, np.where(cls == 11, 11, 9)))
    out = {}
    for nm, a_, b_ in (("range|margin", 4, 11), ("margin|held", 11, 0), ("range|held", 4, 0), ("range|range", 4, 4), ("margin|margin", 11, 11)):
        dd = []
        for (sa, sb) in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
            ka, kb = kind[sa], kind[sb]; za, zb = z[sa], z[sb]
            sel = ((ka == a_) & (kb == b_)) | ((ka == b_) & (kb == a_))
            dd.append(np.abs(za - zb)[sel])
        dd = np.concatenate(dd)
        out[nm] = [int(dd.size), round(float(np.percentile(dd, 50)), 1), round(float(np.percentile(dd, 90)), 1)] if dd.size else None
    print(lab, json.dumps(out))
