"""agent_A v20 copy (2026-09-26; adds the driver v20 core definition -- the centroid-nearest cell among those >= 90% of the
maximum edge distance -- beside the v19 probe's first-maximum core). agent_A (2026-09-26, ADQ-113 "a natural footprint"): the shape of each acted lone on a run -- where its summit sits in
its stamp (km from the stamp's core, the cell farthest from its edge, over the stamp's equivalent radius), the steepest
step between 8-neighbours on the lone and its 2-cell ring (grade), and the stamp's elongation (principal axes, km).

    python lone_shape_probe.py <slug> <field> <run dir> <ref dir> <y0> <x0> <h> <w> <out.json>
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCR))
import cearoi_native_geom_v1 as G  # noqa: E402

RF = SCR.parents[0] / "intermediates" / "rf1"
S8 = np.ones((3, 3), bool)


def main():
    slug, fld, rd, ref = sys.argv[1:5]
    y0, x0, h, w = (int(v) for v in sys.argv[5:9])
    outp = sys.argv[9]
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    part = json.loads((RF / fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
    cls = np.load(RF / part / f"{slug}_partition.npz")["cls"][sw]
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    z = np.load(Path(rd) / f"{slug}_lem.npy").astype(np.float64); zr = np.load(Path(ref) / f"{slug}_lem.npy").astype(np.float64)
    rep = json.loads((Path(rd) / "report.json").read_text(encoding="utf-8"))
    acted = [c for c in (rep.get("lone_prominence_v19") or {}).get("acted", [])]
    lab, _ = ndimage.label(cls == 5, S8)
    res = []
    for c in acted:
        i = c["lone"]; sl = ndimage.find_objects(lab)[i - 1]
        ya, yb, xa, xb = max(0, sl[0].start - 3), min(h, sl[0].stop + 3), max(0, sl[1].start - 3), min(w, sl[1].stop + 3)
        m = lab[ya:yb, xa:xb] == i
        dyk, dxk = (float(v) for v in nt.step_km(float(np.asarray(nt.latlon((ya + yb) / 2 + y0, (xa + xb) / 2 + x0)[0]))))
        zi = z[ya:yb, xa:xb]
        dt = ndimage.distance_transform_edt(m, sampling=(dyk, dxk))
        cy, cx = np.unravel_index(np.argmax(dt), m.shape)      # v19 probe core: the first maximum of the edge distance
        ys9, xs9 = np.nonzero(m & (dt >= 0.9 * dt.max()))      # v20 core (the driver's LONE_CORE_FRAC rule): nearest the centroid
        yc, xc = np.nonzero(m)
        k9 = int(np.argmin(np.hypot((ys9 - yc.mean()) * dyk, (xs9 - xc.mean()) * dxk)))
        cy2, cx2 = int(ys9[k9]), int(xs9[k9])
        ty, tx = np.unravel_index(np.argmax(np.where(m, zi, -np.inf)), m.shape)
        ys, xs = np.nonzero(m)
        P = np.stack([ys * dyk, xs * dxk], 1); P = P - P.mean(0)
        ev = np.sqrt(np.maximum(np.linalg.eigvalsh(np.cov(P.T)), 0.0)) * 2.0 if len(ys) > 2 else np.zeros(2)
        zp = np.pad(zi, 1, mode="edge"); mp = np.pad(m, 1)
        gmax = 0.0; gmax_ring = 0.0
        reg = ndimage.binary_dilation(m, S8, 2)
        for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1), (-1, 1)):
            nb = zp[1 + dy:1 + dy + zi.shape[0], 1 + dx:1 + dx + zi.shape[1]]
            nbm = mp[1 + dy:1 + dy + zi.shape[0], 1 + dx:1 + dx + zi.shape[1]]
            g = np.abs(nb - zi) / (np.hypot(dy * dyk, dx * dxk) * 1000.0)
            sel = m | nbm                           # steps that touch the lone (a lone cell or its neighbour)
            gmax = max(gmax, float(g[sel].max()) if sel.any() else 0.0)
            gmax_ring = max(gmax_ring, float(g[reg & ~sel].max()) if (reg & ~sel).any() else 0.0)
        r_eq = float(np.sqrt(m.sum() * dyk * dxk / np.pi))
        res.append(dict(lone=i, px=int(m.sum()), cell_km=[round(dyk, 2), round(dxk, 2)], stamp_axes_km=[round(float(v), 1) for v in sorted(ev, reverse=True)],
                        summit_from_core_km=round(float(np.hypot((ty - cy) * dyk, (tx - cx) * dxk)), 1), r_eq_km=round(r_eq, 2),
                        summit_from_centroid_core_km=round(float(np.hypot((ty - cy2) * dyk, (tx - cx2) * dxk)), 1),
                        summit_yx=[int(ya + ty + y0), int(xa + tx + x0)], centroid_core_yx=[int(ya + cy2 + y0), int(xa + cx2 + x0)],
                        summit_from_core_over_r_eq=round(float(np.hypot((ty - cy) * dyk, (tx - cx) * dxk)) / max(r_eq, 1e-6), 2),
                        steepest_step_grade_touching_lone=round(gmax, 3), steepest_step_grade_ring_only=round(gmax_ring, 3), top_m=round(float(zi[m].max()), 1),
                        ref_top_m=round(float(zr[ya:yb, xa:xb][m].max()), 1)))
    Path(outp).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


main()
