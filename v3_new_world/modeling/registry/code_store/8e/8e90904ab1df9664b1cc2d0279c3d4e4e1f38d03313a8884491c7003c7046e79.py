"""agent_J: Polnaria's Stage D domain from the v21 field -- the connected groups, the largest range groups and their bboxes."""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import l3_mountain_lem_v34 as D   # noqa: E402  (constants only: DOMAIN_CLS)

RF = S.parent / "intermediates/rf1"
J = Path(__file__).resolve().parent
F = np.load(J / "runs/uplift_field_v21_polnaria/polnaria_uplift_field.npz")
P = np.load(RF / "partition_20260925_v17e_polnaria/polnaria_partition.npz")
cls = P["cls"]
u = F["u_shape"]; prot = F["protect"]; extra = F["lem_extra"]
dom = ~prot & (u > 0) & (np.isin(cls, D.DOMAIN_CLS) | extra)
print("DOMAIN_CLS", D.DOMAIN_CLS, "domain px", int(dom.sum()))
lab, n = ndimage.label(dom, np.ones((3, 3), bool))
sz = np.bincount(lab.ravel())[1:]
objs = ndimage.find_objects(lab)
o = np.argsort(-sz)[:10]
for i in o:
    sl = objs[i]
    m = lab[sl] == i + 1
    rng = int((m & (cls[sl] == 4)).sum())
    print(f"group {i + 1}: px {int(sz[i])}, range px {rng}, bbox y {sl[0].start}-{sl[0].stop} x {sl[1].start}-{sl[1].stop} "
          f"({sl[0].stop - sl[0].start} x {sl[1].stop - sl[1].start})")
labr, nr = ndimage.label(cls == 4, np.ones((3, 3), bool))
szr = np.bincount(labr.ravel())[1:]
objr = ndimage.find_objects(labr)
for i in np.argsort(-szr)[:5]:
    sl = objr[i]
    print(f"range component {i + 1}: px {int(szr[i])}, bbox y {sl[0].start}-{sl[0].stop} x {sl[1].start}-{sl[1].stop}")
upl = F["upl_type"]
for t in (1, 2, 3, 4):
    print("upl_type", t, int((upl == t).sum()))
