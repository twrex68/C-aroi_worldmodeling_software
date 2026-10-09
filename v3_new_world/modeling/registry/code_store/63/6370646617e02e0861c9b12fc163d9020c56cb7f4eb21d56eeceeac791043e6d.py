"""agent_G: where does the fjord interior's smoothness come from -- the landscape model (raw) or the fit + knee?"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
F = np.load(RF / "uplift_field_20260927_v1_kethara" / "kethara_uplift_field.npz")
MK = np.load(HERE / "kethara_masks.npz")
for run in sys.argv[1:]:
    rep = json.loads((HERE / "runs" / run / "report.json").read_text(encoding="utf-8"))
    y0, x0, h, w = rep["window"]
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    z = np.load(HERE / "runs" / run / "kethara_lem.npy").astype(np.float64)
    zr = np.load(HERE / "runs" / run / "kethara_lem_raw.npy").astype(np.float64)
    zs = np.load(HERE / "runs" / run / "kethara_lem_start.npy").astype(np.float64)
    zrec = F["z_start"][sw].astype(np.float64)
    tp = F["upl_peak"][sw].astype(np.float64); tm = F["upl_mean"][sw].astype(np.float64)
    m = MK["interior"][sw].copy(); m[:16] = m[-16:] = False; m[:, :32] = m[:, -32:] = False
    r5 = lambda a: ndimage.maximum_filter(a, 5) - ndimage.minimum_filter(a, 5)
    sf, sr, ss = r5(z) < 10, r5(zr) < 10, r5(zs) < 10
    k0 = zrec + 0.8 * (tp - zrec)
    above = z > k0
    print(run, "interior px", int(m.sum()))
    print("  smooth final", round(sf[m].mean(), 3), "smooth raw", round(sr[m].mean(), 3), "smooth start", round(ss[m].mean(), 3))
    print("  final above knee start k0:", round(above[m].mean(), 3), " smooth-final cells above k0:", round((above & sf)[m].sum() / max(sf[m].sum(), 1), 3))
    print("  raw - start (growth) on smooth-final cells p10/50/90:", np.percentile((zr - zs)[m & sf], [10, 50, 90]).round(0))
    print("  raw - start over interior p10/50/90:", np.percentile((zr - zs)[m], [10, 50, 90]).round(0))
    print("  final z p10/50/90:", np.percentile(z[m], [10, 50, 90]).round(0), " tp p50", np.median(tp[m]).round(0), " tm p50", np.median(tm[m]).round(0), " k0 p50", np.median(k0[m]).round(0))
    print("  raw z p10/50/90:", np.percentile(zr[m], [10, 50, 90]).round(0))
    print("  relief5 raw p50 on smooth-final cells:", np.percentile(r5(zr)[m & sf], [50, 90]).round(1), " relief5 final p50 all interior", np.median(r5(z)[m]).round(1))
