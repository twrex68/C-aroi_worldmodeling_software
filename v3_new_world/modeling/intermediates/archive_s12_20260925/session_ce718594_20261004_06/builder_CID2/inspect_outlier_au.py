"""Same check as inspect_outlier.py, for Arisca-Ulthwain's worst rows (988-989, authored_col~4435,
boundary_col~4720)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cid_lib2 as L

WORKDIR = Path(__file__).resolve().parent


def main():
    cid = np.load(WORKDIR / "arisca_ulthwain_continent_ids.npy")
    land, _, _ = L.load_land("arisca_ulthwain")
    for row in (988, 989):
        seg_lo, seg_hi = 4300, 4900
        row_land = land[row, seg_lo:seg_hi]
        row_cid = cid[row, seg_lo:seg_hi]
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
        print(f"row {row}: authored_col~4435, runs (land?,cid)=start-end:")
        for (v, s, e) in runs:
            print(f"   land={v[0]} cid={v[1]}  cols {s}-{e}  (width {e - s + 1})")


if __name__ == "__main__":
    main()
