"""Does the yellow stroke bend back on itself (two separate x-clusters at the same image row) near native row
~700 on LP (img_row ~ 335), which would make a single per-row mean-column knot meaningless there? Print the
yellow pixel columns at each image row in that neighbourhood."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cid_lib2 as L

ROOT = L.ROOT
PRED = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_CID")


def main():
    corrected = ROOT / "Review" / "Cearoi reference images" / "lp_continent_split_plate- corrected.png"
    draft = PRED / "lp_continent_split_plate.png"
    corr_rgb, draft_rgb, diff, _ = L.registration_diff(corrected, draft)
    yellow = L.yellow_mask(corr_rgb, diff)
    for img_row in range(300, 360):
        cols = np.where(yellow[img_row])[0]
        if len(cols) == 0:
            print(img_row, "no yellow")
            continue
        # cluster columns (gap > 5 => new cluster)
        clusters = []
        cur = [cols[0]]
        for c in cols[1:]:
            if c - cur[-1] <= 5:
                cur.append(c)
            else:
                clusters.append(cur)
                cur = [c]
        clusters.append(cur)
        cluster_desc = [(min(c), max(c)) for c in clusters]
        print(img_row, "n_yellow=", len(cols), "clusters(min,max)=", cluster_desc, "mean=", cols.mean())


if __name__ == "__main__":
    main()
