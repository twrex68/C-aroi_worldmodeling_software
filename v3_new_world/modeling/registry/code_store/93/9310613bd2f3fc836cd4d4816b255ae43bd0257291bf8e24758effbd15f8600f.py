"""agent_A scratch (2026-09-26): check EVERY lone (class 5 component) of a Stage D output for ADQ-113 / R100-5: its final
summit, its target (field lone_target), its record relief above the record ring, its final local base (the median of
the final surface on a ring of land cells within RING_KM outside the footprint) and its prominence above that base.

    python survey_lones.py <slug> <partition> <field> <heights.npy> <out.json> [y0 x0 h w]

A window (y0 x0 h w) restricts the survey to lones whose footprint lies inside it (the heights may be a window array
of that size, or a full sheet array).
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
RING_KM = 5.0


def main():
    slug, part, fld, hp, outp = sys.argv[1:6]
    win = [int(v) for v in sys.argv[6:10]] if len(sys.argv) > 9 else None
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls = P["cls"]; lid = P["lake_id"]
    zr = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    upl = F["upl_type"]; ltg = F["lone_target"]; ceil = F["ceiling"]
    z = np.load(hp, mmap_mode="r")
    Hs, Ws = cls.shape
    if win:
        y0, x0, h, w = win
        sw = (slice(y0, y0 + h), slice(x0, x0 + w))
        cls = cls[sw]; lid = lid[sw]; zr = zr[sw]; upl = upl[sw]; ltg = ltg[sw]; ceil = ceil[sw]
        if z.shape != cls.shape:
            z = z[sw]
    else:
        y0 = x0 = 0
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    step = float(np.mean(nt.mean_step_km()))
    rpx = max(2, int(round(RING_KM / step)))
    wat = np.isin(cls, (0, 1, 2)) | (lid > 0)
    lab, n = ndimage.label(cls == 5, S8)
    rows = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        ya = max(0, sl[0].start - rpx - 1); yb = min(cls.shape[0], sl[0].stop + rpx + 1)
        xa = max(0, sl[1].start - rpx - 1); xb = min(cls.shape[1], sl[1].stop + rpx + 1)
        s2 = (slice(ya, yb), slice(xa, xb))
        m = lab[s2] == i
        touches_edge = win is not None and (sl[0].start == 0 or sl[1].start == 0 or sl[0].stop == cls.shape[0] or sl[1].stop == cls.shape[1])
        ring = ndimage.binary_dilation(m, S8, rpx) & ~m & ~wat[s2] & (cls[s2] != 5)
        if not ring.any():
            ring = ndimage.binary_dilation(m, S8, rpx) & ~m
        zi = np.asarray(z[s2], np.float64); zri = np.asarray(zr[s2], np.float64)
        top = float(zi[m].max()); tgt = float(ltg[s2][m].max()); rtop = float(zri[m].max())
        base = float(np.median(zi[ring])); rbase = float(np.median(zri[ring]))
        iy, ix = np.unravel_index(np.argmax(np.where(m, zi, -np.inf)), zi.shape)
        onup = bool(ndimage.binary_dilation(m, S8, 3)[upl[s2] > 0].any())
        rows.append(dict(lone=i, y=int(ya + iy + y0), x=int(xa + ix + x0), px=int(m.sum()), top=round(top, 1), target=round(tgt, 1),
                         record_top=round(rtop, 1), record_ring_base=round(rbase, 1), record_relief=round(rtop - rbase, 1),
                         base=round(base, 1), ring_p90=round(float(np.percentile(zi[ring], 90)), 1), prominence=round(top - base, 1),
                         on_upland=onup, window_edge=bool(touches_edge), ceiling_max=round(float(ceil[s2][m].max()), 1)))
    arr = lambda k: np.array([r[k] for r in rows], np.float64)  # noqa: E731
    pr = arr("prominence"); rr = arr("record_relief")
    thr = np.maximum(30.0, 0.5 * np.maximum(rr, 0.0))
    fail = pr < thr
    summ = dict(slug=slug, heights=str(hp), window=win, step_km=round(step, 4), ring_km=RING_KM, ring_px=rpx, lones=len(rows),
                prominence_p1_p5_p50=[round(float(np.percentile(pr, q)), 1) for q in (1, 5, 50)] if rows else None,
                negative_prominence=int((pr < 0).sum()), below_30m=int((pr < 30).sum()),
                fail_proposed_gate=int(fail.sum()), fail_proposed_gate_on_upland=int((fail & arr("on_upland").astype(bool)).sum()),
                gate="prominence >= max(30 m, 0.5 x record relief above the record ring)",
                worst=sorted([r for r, f in zip(rows, fail) if f], key=lambda r: r["prominence"] - max(30.0, 0.5 * r["record_relief"]))[:25])
    Path(outp).write_text(json.dumps(dict(summary=summ, rows=rows), indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in summ.items() if k != "worst"}, indent=1))
    for r in summ["worst"][:25]:
        print(r)


main()
