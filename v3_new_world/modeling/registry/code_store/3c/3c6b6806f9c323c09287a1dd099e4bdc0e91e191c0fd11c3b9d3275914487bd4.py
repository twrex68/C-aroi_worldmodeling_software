"""agent_A scratch (2026-09-26): the approach groups of a pass complex (the 2-px ring's non-mountain land, grouped along the
ring) and, for each, the connected low-ground region it opens into (non-mountain, non-pass land in a padded bbox):
its size, whether it reaches the bbox border (an OPEN side) or is enclosed (a POCKET), and its record / surface heights.

    python probe_pockets.py <driver.py> <slug> <field> <heights.npy> <y0> <x0> <h> <w> [pad]
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCR))
RF = SCR.parents[0] / "intermediates" / "rf1"
S8 = np.ones((3, 3), bool)


def main():
    drv, slug, fld, hp = sys.argv[1:5]
    y0, x0, h, w = (int(v) for v in sys.argv[5:9])
    pad = int(sys.argv[9]) if len(sys.argv) > 9 else 40
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    part = json.loads((RF / fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls = P["cls"][sw]
    zr = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
    z = np.load(hp, mmap_mode="r")
    z = np.asarray(z[sw] if z.shape != cls.shape else z, np.float64)
    prot = F["protect"][sw]; pcol = F["pass_col"][sw]
    cand = np.isin(cls, (7, 9)) & prot & ~pcol
    lab, n = ndimage.label(cand, S8)
    mtn = np.isin(cls, (4, 5)); wat = np.isin(cls, (0, 1, 2))
    low = ~mtn & ~np.isin(cls, (7, 9)) & ~wat
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None or (lab == i).sum() < 20:
            continue
        ya, yb = max(0, sl[0].start - pad), min(h, sl[0].stop + pad); xa, xb = max(0, sl[1].start - pad), min(w, sl[1].stop + pad)
        bs = (slice(ya, yb), slice(xa, xb))
        cx = lab[bs] == i
        ring = ndimage.binary_dilation(cx, S8, 2) & ~cx
        appr = ring & low[bs]
        la, na = ndimage.label(appr, S8)
        lo_lab, _ = ndimage.label(low[bs], S8)
        border = np.zeros(cx.shape, bool); border[0, :] = border[-1, :] = border[:, 0] = border[:, -1] = True
        print(f"complex {i}: px {int(cx.sum())} record {np.median(zr[bs][cx]):.1f} surface p50 {np.median(z[bs][cx]):.1f}")
        for g in range(1, na + 1):
            gm = la == g
            regs = np.unique(lo_lab[gm]); regs = regs[regs > 0]
            rm = np.isin(lo_lab, regs)
            print(dict(group=g, ring_px=int(gm.sum()), low_regions=regs.tolist(), region_px=int(rm.sum()), open=bool((rm & border).any()),
                       region_record_p10_50_90=np.percentile(zr[bs][rm], (10, 50, 90)).round(1).tolist(),
                       region_surface_p10_50_90=np.percentile(z[bs][rm], (10, 50, 90)).round(1).tolist(),
                       ring_record_p50=round(float(np.median(zr[bs][gm])), 1), ring_surface_p50=round(float(np.median(z[bs][gm])), 1),
                       region_classes={int(k): int(v) for k, v in zip(*np.unique(cls[bs][rm], return_counts=True))}))


main()
