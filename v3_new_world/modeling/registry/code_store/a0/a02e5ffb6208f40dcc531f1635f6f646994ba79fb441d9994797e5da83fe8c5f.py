"""agent_E scratch (v26 evidence): the W1 lone massifs (cls 5 in the Stage D domain) per run -- mean, summit, 5-cell relief,
the model's carving (start - raw), the channel density on the lone cells (the engine's routing, acc >= 12 km2), and the
EDGE STEP: per lone, the median final height of its footprint's edge cells minus the median of the 2-cell land ring
outside it (a pedestal shows as a large positive step).
    python lones26.py <run> [<run> ...]"""
import json
import sys

import numpy as np
from scipy import ndimage

from measure import RF, RUNS, SLUG, WINDOWS, drainage_density, geom_window, pct

W = WINDOWS["w1"]
y0, x0, h, w = W["y0"], W["x0"], W["h"], W["w"]
s = (slice(y0, y0 + h), slice(x0, x0 + w))
P = np.load(RF / "partition_20260924_v17d_lp" / f"{SLUG}_partition.npz")
cls = P["cls"][s]
F = np.load(RF / "uplift_field_20260926_v6_lp" / f"{SLUG}_uplift_field.npz")
accf = F["acc_crit_km2"][s].astype(np.float64)
geom = geom_window(y0, x0, h, w)
seeds = np.isin(cls, (0, 1, 2)); seeds[0, :] = seeds[-1, :] = seeds[:, 0] = seeds[:, -1] = True
S8 = np.ones((3, 3), bool)
out = {}
for nm in sys.argv[1:]:
    d = RUNS / nm
    z = np.load(d / f"{SLUG}_lem.npy").astype(np.float64); raw = np.load(d / f"{SLUG}_lem_raw.npy").astype(np.float64)
    st = np.load(d / f"{SLUG}_lem_start.npy").astype(np.float64); dom = np.load(d / f"{SLUG}_lem_domain.npy")
    m = dom & (cls == 5)
    lab, n = ndimage.label(m, S8)
    r5 = ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)
    steps, rows = [], []
    for i in range(1, n + 1):
        mi = lab == i
        if mi.sum() < 50:
            continue
        edge = mi & ~ndimage.binary_erosion(mi, S8)
        ring = ndimage.binary_dilation(mi, S8, 2) & ~mi & ~np.isin(cls, (0, 1, 2))
        stp = float(np.median(z[edge]) - np.median(z[ring]))
        steps.append(stp)
        rows.append(dict(lone=i, px=int(mi.sum()), summit=round(float(z[mi].max())), mean=round(float(z[mi].mean())), edge_step_m=round(stp, 1),
                         start_edge_minus_ring_m=round(float(np.median(st[edge]) - np.median(st[ring])), 1)))
    dd, _ = drainage_density(z, seeds, geom, accf, m)
    out[nm] = dict(px=int(m.sum()), mean=round(float(z[m].mean()), 1), summit_p50=round(float(np.median([r["summit"] for r in rows])), 1),
                   relief5_p10_p50_p90=pct(r5[m]), carved_p50_p90=pct((st - raw)[m], (50, 90)), channel_density=dd, lones=rows)
    print(nm, json.dumps({k: v for k, v in out[nm].items() if k != "lones"}), flush=True)
    for r in rows:
        print("   ", r)
(RUNS / "lones26_w1.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
