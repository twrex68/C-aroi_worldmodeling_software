"""[builder_V25PROOF, read-only diagnostic] For a given window+flag, recompute lab_l = ndimage.label(cls==5) exactly
as l3_mountain_lem_v41.py does (line 3478), find every 'near-top' (within 0.5 m of the component's own max) pixel of
each violated lone component, and print each one's own local ceiling/lone_target (from the Stage C field actually
used for that run) plus its realized z -- to establish, per pixel, whether the tie is 'everyone sitting at their
own raised target' (legitimate cluster) or a genuine overshoot. This grounds the v43 patch design and the lone-6
verdict in direct evidence rather than inference.
"""
import sys
import json
import numpy as np
from pathlib import Path
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "builder_D47"))
import lib_moat_v1 as M  # noqa: E402

SLUG = "alturasia"
PART = "partition_20260924_v17d_alturasia"


def main():
    wname, flag, comp_ids_csv, y0, x0, h, w = sys.argv[1:8]
    y0, x0, h, w = int(y0), int(x0), int(h), int(w)
    comp_ids = [int(c) for c in comp_ids_csv.split(",")]

    part = np.load(M.RF / PART / f"{SLUG}_partition.npz", allow_pickle=True)
    cls_win = part["cls"][y0:y0 + h, x0:x0 + w]
    field_dir = HERE.parent / "builder_D47V25" / f"outC_v25_flag{flag}"
    F = np.load(field_dir / f"{SLUG}_uplift_field.npz")
    ceil_win = F["ceiling"][y0:y0 + h, x0:x0 + w]
    ltgt_win = F["lone_target"][y0:y0 + h, x0:x0 + w]
    prot_win = F["protect"][y0:y0 + h, x0:x0 + w]
    z = np.load(HERE / f"outD_{wname}_{flag}" / f"{SLUG}_lem.npy")
    assert z.shape == cls_win.shape, (z.shape, cls_win.shape)

    lab_l, n_l = ndimage.label(cls_win == 5, np.ones((3, 3), bool))
    print(f"window {wname} flag={flag}: {n_l} lab_l components total")
    for i in comp_ids:
        m = (lab_l == i) & ~prot_win
        if not m.any():
            print(f"lone {i}: empty / all protected, skip")
            continue
        zi = np.where(m, z, -np.inf)
        top = float(zi.max())
        near = m & (z >= top - 0.5)
        ys, xs = np.nonzero(near)
        print(f"--- lone {i}: mask_px={int(m.sum())} top={top:.2f} near_top_px={ys.size} ---")
        for y_, x_ in zip(ys.tolist(), xs.tolist()):
            gy, gx = y0 + y_, x0 + x_
            print(f"   local=({y_:4d},{x_:4d}) global=({gy},{gx}) z={z[y_, x_]:.2f} "
                  f"ceiling={ceil_win[y_, x_]:.2f} lone_target={ltgt_win[y_, x_]:.2f} "
                  f"z-lone_target={z[y_, x_]-ltgt_win[y_, x_]:+.2f}")
        if ys.size > 1:
            d = np.hypot((ys - ys[0]), (xs - xs[0]))
            print(f"   max pairwise spread (vs first near-top px), native px: {np.ptp(ys)},{np.ptp(xs)}")


if __name__ == "__main__":
    main()
