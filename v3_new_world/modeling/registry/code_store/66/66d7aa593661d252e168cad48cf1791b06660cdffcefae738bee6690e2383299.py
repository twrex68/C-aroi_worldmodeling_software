"""agent_H: v32's fit (part 3 with part 2's exclusion; the one s of the ruling, and the sloc option) on a FULL-SHEET rollout
group, read-only: the rollout's own raw model (its uplift, not v32's part 1) -- the D33 question: does the fit itself pin?
python emu_full.py SLUG FIELD_GEN LEM_GEN GROUP [sloc ...]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

AG = Path(__file__).resolve().parent
sys.path.insert(0, str(AG))
from emu import fit  # noqa: E402

import cearoi_native_geom_v1 as G  # noqa: E402

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")


def main():
    slug, fg, lg, grp = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    slocs = [float(v) for v in sys.argv[5:]]
    F = np.load(RF / fg / f"{slug}_uplift_field.npz")
    table = json.loads((RF / fg / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
    cls = np.load(RF / table["inputs"]["partition"] / f"{slug}_partition.npz")["cls"]
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json"); dyx = nt.mean_step_km()
    dom = np.load(RF / lg / f"{slug}_lem_domain.npy")
    sel = dom & (F["upl_type"] == 2) & (F["upl_group"] == grp)
    ys, xs = np.nonzero(sel)
    pad = 60
    y0, y1, x0, x1 = max(0, ys.min() - pad), min(sel.shape[0], ys.max() + pad + 1), max(0, xs.min() - pad), min(sel.shape[1], xs.max() + pad + 1)
    bb = (slice(y0, y1), slice(x0, x1))
    selb = sel[bb]
    raw = np.load(RF / lg / f"{slug}_lem_raw.npy", mmap_mode="r")[bb].astype(np.float64)
    fin = np.load(RF / lg / f"{slug}_lem.npy", mmap_mode="r")[bb].astype(np.float64)
    zs = F["z_start"][bb].astype(np.float32).astype(np.float64); tm = F["upl_mean"][bb].astype(np.float64); tp = F["upl_peak"][bb].astype(np.float64)
    ln = cls == 5
    dl = ndimage.distance_transform_edt(~ln[max(0, y0 - 30):y1 + 30, max(0, x0 - 30):x1 + 30], sampling=dyx)[y0 - max(0, y0 - 30):y0 - max(0, y0 - 30) + (y1 - y0), x0 - max(0, x0 - 30):x0 - max(0, x0 - 30) + (x1 - x0)]
    kept = (dl > 10.0)[selb]
    plain = selb & ~np.isin(cls[bb], (4, 5, 6, 11)) & (dl > 10.0)
    yy, xx = np.nonzero(selb)
    capw = tm + 1.4 * np.maximum(tp - tm, 150.0)
    r5f = ndimage.maximum_filter(fin, 5) - ndimage.minimum_filter(fin, 5)
    print(json.dumps(dict(slug=slug, group=grp, px=int(selb.sum()), excluded=int((~kept).sum()),
                          rollout_final=dict(plain_r5_p50=round(float(np.median(r5f[plain])), 1), within5_v32cap=round(float((fin[selb] >= capw[selb] - 5).mean()), 4),
                                             within5_ruled_widened_cap=round(float((fin[selb] >= capw[selb] - 5).mean()), 4),
                                             mean_err=round(float(fin[selb].mean() - tm[selb].mean()) / float(tm[selb].mean()), 4)))))
    for sl in [None] + slocs:
        kw = dict(sloc=sl, yy=yy + y0, xx=xx + x0, dyx=dyx) if sl else {}
        zf, info, cap = fit(raw[selb], zs[selb], tm[selb], tp[selb], kept, **kw)
        z = fin.copy(); z[selb] = zf
        r5 = ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)
        at = zf >= cap - 5.0
        print(json.dumps(dict(fit=("local s %g km" % sl) if sl else "one s (the ruling)", **info, plain_r5_p10_p50_p90=[round(float(np.percentile(r5[plain], q)), 1) for q in (10, 50, 90)],
                              within5_cap_all=round(float(at.mean()), 4), within5_cap_kept=round(float(at[kept].mean()), 4),
                              within5_cap_excluded=round(float(at[~kept].mean()), 4) if (~kept).any() else None,
                              mean_err_all=round(float(zf.mean() - tm[selb].mean()) / float(tm[selb].mean()), 4))))


if __name__ == "__main__":
    main()
