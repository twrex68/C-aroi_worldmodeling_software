"""Inspect why row ~700-704 on LP shows a ~320 native-px (64 display-px) deviation between the authored line
and the nearest 1<->2 transition -- is it a real geometric artifact (complex coastline / nearest-seed effect)
or a measurement-script issue (e.g. the authored column at that row sits over open sea, not land)?"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cid_lib2 as L

WORKDIR = Path(__file__).resolve().parent


def main():
    cid = np.load(WORKDIR / "lp_continent_ids.npy")
    land, _, _ = L.load_land("lp")
    for row in (700, 702, 704):
        seg_lo, seg_hi = 4400, 5300
        row_land = land[row, seg_lo:seg_hi]
        row_cid = cid[row, seg_lo:seg_hi]
        # print compact run-length summary
        runs = []
        cur = None
        start = seg_lo
        for i, (l_, c_) in enumerate(zip(row_land, row_cid), start=seg_lo):
            v = (bool(l_), int(c_))
            if cur is None:
                cur = v; start = i
            elif v != cur:
                runs.append((cur, start, i - 1))
                cur = v; start = i
        runs.append((cur, start, seg_lo + len(row_land) - 1))
        print(f"row {row}: authored_col~4770-4772, runs (land?,cid)=start-end:")
        for (v, s, e) in runs:
            if e - s >= 0:
                print(f"   land={v[0]} cid={v[1]}  cols {s}-{e}  (width {e - s + 1})")
    print()
    print("land at row700,col4770:", land[700, 4770], "cid:", cid[700, 4770])
    print("land at row700,col5092:", land[700, 5092], "cid:", cid[700, 5092])
    # check a wider column range for any land at all near col 4770 at row 700
    print("land fraction row700 cols 4000-5300:", land[700, 4000:5300].mean())


if __name__ == "__main__":
    main()
