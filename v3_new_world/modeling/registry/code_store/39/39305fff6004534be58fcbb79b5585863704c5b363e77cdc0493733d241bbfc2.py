"""agent_G2 (read-only): closed depressions in a Stage D window output: an epsilon priority-flood (E5.fill_epsilon, outlets =
the window border and water), the fill depth over the KT-1 group cells (or the range cells): share > 1 m / > 5 m, the
number of depressions deeper than 1 m, p99 / max depth. Also the raw model surface (lem_raw) of the first run.
    python pits.py region|range label=dir ..."""
import json
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS))
import cearoi_erosion_v6 as E5  # noqa: E402
RF = SCRIPTS.parent / "intermediates/rf1"
kind = sys.argv[1]
F = np.load(RF / "uplift_field_20260927_v1_kal_torith" / "kal_torith_uplift_field.npz") if kind == "region" else None
first = True
for p in sys.argv[2:]:
    lab, d = p.rsplit("=", 1); d = Path(d)
    rep = json.loads((d / "report.json").read_text(encoding="utf-8"))
    y0, x0, h, w = rep["window"]
    cls = np.load(RF / rep["partition"] / "kal_torith_partition.npz")["cls"][y0:y0 + h, x0:x0 + w]
    dom = np.load(d / "kal_torith_lem_domain.npy")
    if kind == "region":
        m = dom & (F["upl_type"][y0:y0 + h, x0:x0 + w] == 2) & (F["upl_group"][y0:y0 + h, x0:x0 + w] == 40001)
    else:
        m = dom & (cls == 4)
    outl = np.isin(cls, (0, 1, 2)).copy(); outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
    for nm, f in ((lab, "kal_torith_lem.npy"), ("raw model", "kal_torith_lem_raw.npy")):
        if nm == "raw model" and not first:
            continue
        z = np.load(d / f).astype(np.float64)
        zf = np.asarray(E5.fill_epsilon(z.copy(), np.ascontiguousarray(outl), 1e-4, np.ones(8, np.float64), False)).reshape(h, w)
        dep = zf - z
        lb, n = ndimage.label(m & (dep > 1.0), np.ones((3, 3), bool))
        print(f"{nm:28s} depth>1m {float((dep[m] > 1).mean()):.4f} >5m {float((dep[m] > 5).mean()):.4f} depressions>1m {n} "
              f"p99 {np.percentile(dep[m], 99):.1f} max {dep[m].max():.1f} m", flush=True)
    first = False
