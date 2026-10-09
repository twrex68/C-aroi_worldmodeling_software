"""agent_A scratch (2026-09-26): survey every pass polygon (class 7 authored, class 9 corridor) on a sheet: size, record
height (constant or not), protection, released as an upland col (pass_col), and the ring geometry the ADQ-112 saddle
needs: how many separate FLANK groups (range/lone cells touching it) and APPROACH groups (other land touching it).

    python survey_passes.py <slug> <partition> <field> <out.json>
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
S8 = np.ones((3, 3), bool)


def main():
    slug, part, fld, outp = sys.argv[1:5]
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls = P["cls"]; lid = P["lake_id"]
    zr = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    prot = F["protect"]; pcol = F["pass_col"]; upl = F["upl_type"]
    rows = []
    for c in (7, 9):
        lab, n = ndimage.label(cls == c, S8)
        for i, sl in enumerate(ndimage.find_objects(lab), 1):
            if sl is None:
                continue
            y0 = max(0, sl[0].start - 6); y1 = min(cls.shape[0], sl[0].stop + 6)
            x0 = max(0, sl[1].start - 6); x1 = min(cls.shape[1], sl[1].stop + 6)
            s2 = (slice(y0, y1), slice(x0, x1))
            m = lab[s2] == i
            cl = cls[s2]
            ring = ndimage.binary_dilation(m, S8, 2) & ~m
            flank = ring & np.isin(cl, (4, 5))
            wat = np.isin(cl, (0, 1, 2)) | (lid[s2] > 0)
            appr = ring & ~np.isin(cl, (4, 5, 7, 9)) & ~wat
            # flank / approach groups: connected along the ring (8-connectivity on the 2-px ring)
            _, nf = ndimage.label(flank, S8)
            la, na = ndimage.label(appr, S8)
            asz = sorted(np.bincount(la.ravel())[1:].tolist(), reverse=True)
            z = np.asarray(zr[s2], np.float64)[m]
            rows.append(dict(cls=c, comp=i, px=int(m.sum()), bbox=[y0 + 6 if sl[0].start >= 6 else sl[0].start, sl[0].stop, sl[1].start, sl[1].stop],
                             rec_min=round(float(z.min()), 1), rec_max=round(float(z.max()), 1), rec_const=bool(np.ptp(z) < 0.05),
                             prot_share=round(float(prot[s2][m].mean()), 3), pcol_share=round(float(pcol[s2][m].mean()), 3),
                             upl_share=round(float((upl[s2][m] > 0).mean()), 3),
                             ring_px=int(ring.sum()), flank_px=int(flank.sum()), flank_groups=int(nf), approach_groups=int(na),
                             approach_sizes=asz[:4], water_ring_px=int((ring & wat).sum()),
                             ring_classes={int(k): int(v) for k, v in zip(*np.unique(cl[ring], return_counts=True))}))
    summ = {}
    for c in (7, 9):
        rr = [r for r in rows if r["cls"] == c]
        inr = [r for r in rr if r["flank_px"] > 0 and r["pcol_share"] < 0.5 and r["prot_share"] > 0.5]
        summ[c] = dict(components=len(rr), px=sum(r["px"] for r in rr), rec_const=sum(r["rec_const"] for r in rr),
                       protected=sum(r["prot_share"] > 0.5 for r in rr), released_cols=sum(r["pcol_share"] >= 0.5 for r in rr),
                       touching_mountains_held=len(inr), touching_mountains_held_px=sum(r["px"] for r in inr),
                       flank_groups_hist={k: sum(1 for r in inr if min(r["flank_groups"], 3) == k) for k in (1, 2, 3)},
                       approach_groups_hist={k: sum(1 for r in inr if min(r["approach_groups"], 3) == k) for k in (0, 1, 2, 3)},
                       size_p10_50_90=[int(v) for v in np.percentile([r["px"] for r in rr], (10, 50, 90))] if rr else None)
    out = dict(slug=slug, partition=part, field=fld, summary=summ, rows=rows)
    Path(outp).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(summ, indent=1))


main()
