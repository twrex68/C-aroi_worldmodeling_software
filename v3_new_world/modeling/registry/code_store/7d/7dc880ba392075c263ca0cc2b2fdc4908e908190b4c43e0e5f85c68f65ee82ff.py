"""agent_A scratch (2026-09-26): explore the pass polygons (class 7, 9) of a sheet around a point -- classes, record
heights, protection, ceilings, the Stage C pass_col field -- to design the ADQ-112 saddle mechanism.

    python explore_passes.py <slug> <partition> <field> <y0> <x0> <h> <w>
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")


def main():
    slug, part, fld = sys.argv[1:4]
    y0, x0, h, w = (int(v) for v in sys.argv[4:8])
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    P = np.load(RF / part / f"{slug}_partition.npz")
    print("partition keys", P.files)
    cls = P["cls"][sw]
    cid = P["corridor_id"][sw] if "corridor_id" in P.files else None
    zr = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    print("field keys", F.files)
    prot = F["protect"][sw]; ceil = F["ceiling"][sw]; zs = F["z_start"][sw]; u = F["u_shape"][sw]
    upl = F["upl_type"][sw]; pcol = F["pass_col"][sw]; outl = F["outlets"][sw]
    fam = F["family"][sw]
    vals, cnt = np.unique(cls, return_counts=True)
    print("class px in window:", dict(zip(vals.tolist(), cnt.tolist())))
    for c in (7, 9):
        m = cls == c
        if not m.any():
            continue
        lab, n = ndimage.label(m, np.ones((3, 3), bool))
        print(f"--- class {c}: {n} components")
        for i, sl in enumerate(ndimage.find_objects(lab), 1):
            mm = lab == i
            zz = zr[mm]
            nb = ndimage.binary_dilation(mm, np.ones((3, 3), bool), 2) & ~mm
            nbc = np.unique(cls[nb], return_counts=True)
            cc = np.unique(cid[mm]) if cid is not None else None
            print(dict(comp=i, px=int(mm.sum()), bbox=[sl[0].start + y0, sl[0].stop + y0, sl[1].start + x0, sl[1].stop + x0],
                       corridor_ids=cc.tolist() if cc is not None else None,
                       rec_min=round(float(zz.min()), 1), rec_max=round(float(zz.max()), 1), rec_unique=int(np.unique(zz).size),
                       prot_share=round(float(prot[mm].mean()), 3), pcol_px=int(pcol[mm].sum()), upl_px=int((upl[mm] > 0).sum()),
                       u_max=round(float(u[mm].max()), 4), zs_minus_rec_max=round(float(np.abs(zs[mm] - zr[mm]).max()), 3),
                       ceil_finite=int(np.isfinite(ceil[mm]).sum()), outlets=int(outl[mm].sum()),
                       fam=np.unique(fam[mm]).tolist(),
                       ring_classes=dict(zip(nbc[0].tolist(), nbc[1].tolist())),
                       ring_rec_p10_50_90=[round(float(v), 1) for v in np.percentile(zr[nb], (10, 50, 90))]))
    # ranges nearby: record heights and ceilings
    m4 = cls == 4
    if m4.any():
        print("range px", int(m4.sum()), "rec p10/50/90", np.percentile(zr[m4], (10, 50, 90)).round(1).tolist(),
              "ceil p50", float(np.median(ceil[m4][np.isfinite(ceil[m4])])) if np.isfinite(ceil[m4]).any() else None)
    for c in (11, 12, 8, 6, 5):
        mc = cls == c
        if mc.any():
            print(f"class {c}: px {int(mc.sum())} rec p10/50/90 {np.percentile(zr[mc], (10, 50, 90)).round(1).tolist()} prot share {prot[mc].mean():.3f}")
    js = json.loads((RF / part / f"{slug}_partition.json").read_text(encoding="utf-8"))
    for c in js["pass_corridors"]:
        ty, tx = c["throat_yx"]
        if y0 <= ty < y0 + h and x0 <= tx < x0 + w:
            print("corridor in window:", c, "rec at throat", round(float(zr[ty - y0, tx - x0]), 1))


main()
