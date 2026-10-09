"""agent_A2 scratch: on the full-sheet v6 ET Stage D (mountain_lem_20260926_v6_ela_tarem, read only): for every lone, its
crater / moat split into domain cells and HELD cells (outside the Stage D domain), as lone_checks measures them (the ring
region = footprint dilated by ring_px; moat = the 2-cell ring). Which shape failures can Stage D reach at all?"""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
RUN = RF / "mountain_lem_20260926_v6_ela_tarem"
S8 = np.ones((3, 3), bool)


def fill_from_edge(zi, region):
    zi = np.asarray(zi, np.float64)
    inner = region & ndimage.binary_erosion(region, S8)
    mk = np.where(inner, float(zi.max()) + 1e4, zi)
    for _ in range(20000):
        nw = np.where(inner, np.maximum(ndimage.grey_erosion(mk, footprint=S8), zi), zi)
        if np.array_equal(nw, mk):
            break
        mk = nw
    return mk


r = json.loads((RUN / "report.json").read_text(encoding="utf-8"))
lp = r["lone_prominence_v19"]
rpx = lp["constants"]["ring_px"]
cls = np.load(RF / r["partition"] / "ela_tarem_partition.npz")["cls"]
z = np.load(RUN / "ela_tarem_lem.npy", mmap_mode="r")
dom = np.load(RUN / "ela_tarem_lem_domain.npy", mmap_mode="r")
lab = ndimage.label(cls == 5, S8)[0]
objs = ndimage.find_objects(lab)
rows = {c["lone"]: c for c in lp["all_rows"]}
tot = dict(moat_fail=0, moat_fail_held_only=0, moat_fail_domain=0, crater_fail=0, crater_fail_held_only=0)
out = []
for i, sl in enumerate(objs, 1):
    if sl is None:
        continue
    ya, yb = max(0, sl[0].start - rpx - 2), min(cls.shape[0], sl[0].stop + rpx + 2)
    xa, xb = max(0, sl[1].start - rpx - 2), min(cls.shape[1], sl[1].stop + rpx + 2)
    s2 = (slice(ya, yb), slice(xa, xb))
    m = lab[s2] == i
    zi = np.asarray(z[s2], np.float64); dm = np.asarray(dom[s2])
    dep = fill_from_edge(zi, ndimage.binary_dilation(m, S8, rpx)) - zi
    inner = ndimage.binary_dilation(m, S8, 2) & ~m
    md = float(dep[inner & dm].max()) if (inner & dm).any() else 0.0
    mh = float(dep[inner & ~dm].max()) if (inner & ~dm).any() else 0.0
    cd = float(dep[m & dm].max()) if (m & dm).any() else 0.0
    ch = float(dep[m & ~dm].max()) if (m & ~dm).any() else 0.0
    c = rows[i]
    if c["moat_m"] > 10.0:
        tot["moat_fail"] += 1
        tot["moat_fail_held_only"] += int(md <= 10.0)
        tot["moat_fail_domain"] += int(md > 10.0)
    if c["crater_m"] > 5.0:
        tot["crater_fail"] += 1
        tot["crater_fail_held_only"] += int(cd <= 5.0)
    out.append(dict(lone=i, px=c["px"], acted=c["acted"], moat=c["moat_m"], moat_domain=round(md, 1), moat_held=round(mh, 1),
                    crater=c["crater_m"], crater_domain=round(cd, 1), crater_held=round(ch, 1)))
for o in out:
    if o["acted"] or o["lone"] in (41, 45, 25, 3, 70):
        print(o)
print("all 70 lones:", tot)
(Path(__file__).parent / "sheet_split_v6_ela_tarem.json").write_text(json.dumps(dict(totals=tot, lones=out), indent=0), encoding="utf-8")
