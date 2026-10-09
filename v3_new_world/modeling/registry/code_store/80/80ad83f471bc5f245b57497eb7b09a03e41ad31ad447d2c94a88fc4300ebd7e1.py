"""agent_A scratch (2026-09-26): look at a window of a sheet -- class map, record heights, and one or more height arrays
(full-sheet .npy) -- as a plate at physical proportions (render_phys) with the pass / lone polygons outlined.

    python look_window.py <slug> <partition> <y0> <x0> <h> <w> <out.png> <label1>=<sheet.npy> [<label2>=<sheet.npy> ...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCR / "_s12_patchers" / "scratch_2026-09-25"))
sys.path.insert(0, str(SCR))
from render_phys import phys, tint_shade  # noqa: E402

RF = SCR.parents[0] / "intermediates" / "rf1"
PAL = {0: (40, 70, 140), 1: (60, 90, 170), 2: (90, 140, 210), 3: (0, 200, 255), 4: (120, 60, 30), 5: (200, 60, 40), 6: (170, 140, 80),
       7: (255, 0, 255), 8: (80, 200, 80), 9: (255, 140, 0), 10: (120, 0, 120), 11: (200, 190, 150), 12: (225, 235, 200)}


def main():
    slug, part = sys.argv[1:3]
    y0, x0, h, w = (int(v) for v in sys.argv[3:7])
    outp = sys.argv[7]
    arrs = [s.split("=", 1) for s in sys.argv[8:]]
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls = P["cls"][sw]; lid = P["lake_id"][sw]
    wat = np.isin(cls, (0, 1, 2)) | (lid > 0)
    zr = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
    kmpx = 1.0
    ims = []
    cim = np.zeros(cls.shape + (3,), np.uint8)
    for k, c in PAL.items():
        cim[cls == k] = c
    cp, _, inside = phys(cls.astype(np.float64), wat, slug, y0, x0, kmpx)
    ci = np.zeros(cp.shape + (3,), np.uint8)
    cpi = np.rint(cp).astype(int)
    for k, c in PAL.items():
        ci[cpi == k] = c
    ci[~inside] = (230, 230, 230)
    ims.append(("classes (7 magenta, 9 orange, 4 brown, 5 red, 11 tan)", ci))
    pm, _, _ = phys(np.isin(cls, (7, 9)).astype(np.float64), wat, slug, y0, x0, kmpx)
    edge = (pm > 0.5) & ~ndimage.binary_erosion(pm > 0.5)
    for lab, src in [("record", None)] + arrs:
        if src is None:
            z = zr
        else:
            zl = np.load(src, mmap_mode="r")
            z = np.asarray(zl if zl.shape == (h, w) else zl[sw], np.float64)     # a window run's array, or a full sheet
        zp, wp, inside = phys(z, wat, slug, y0, x0, kmpx)
        im = tint_shade(zp, wp, kmpx); im[~inside] = (230, 230, 230); im[edge] = (255, 0, 255)
        ims.append((lab, im))
    H_, W_ = ims[0][1].shape[:2]
    cols = min(3, len(ims)); rows = (len(ims) + cols - 1) // cols
    cv = Image.new("RGB", (cols * (W_ + 8), rows * (H_ + 22)), (245, 245, 245))
    dr = ImageDraw.Draw(cv)
    for i, (lab, im) in enumerate(ims):
        r_, c_ = divmod(i, cols)
        cv.paste(Image.fromarray(im), (c_ * (W_ + 8), r_ * (H_ + 22) + 20))
        dr.text((c_ * (W_ + 8) + 4, r_ * (H_ + 22) + 4), lab, fill=(0, 0, 0))
    cv.save(outp)
    print("wrote", outp, cv.size)


main()
