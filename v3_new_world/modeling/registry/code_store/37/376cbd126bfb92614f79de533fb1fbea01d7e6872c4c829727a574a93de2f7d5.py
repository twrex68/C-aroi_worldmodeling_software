"""agent_G2 (read-only): comp 32's bands on the v30 rollout final, the dev v31 final, and the dev final with v30's margins
pasted back (is the emulation / driver difference the margins?)."""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS))
import cearoi_f5_metrics_v1 as F5  # noqa: E402
RF = SCRIPTS.parent / "intermediates/rf1"
G2 = Path(__file__).parent
cls = np.load(RF / "partition_20260924_v17d_kal_torith/kal_torith_partition.npz")["cls"]
dom = np.load(RF / "mountain_lem_20260927_v1_kal_torith/kal_torith_lem_domain.npy")
z30 = np.load(RF / "mountain_lem_20260927_v1_kal_torith/kal_torith_lem.npy", mmap_mode="r")
z31 = np.load(G2 / "runs/kt_full_dev_lo6/kal_torith_lem.npy", mmap_mode="r")
lab, n = ndimage.label(cls == 4, np.ones((3, 3), bool))
sl = ndimage.find_objects(lab)[31]
p = 60
S = (slice(sl[0].start - p, sl[0].stop + p), slice(sl[1].start - p, sl[1].stop + p))
m = (lab[S] == 32) & dom[S]
a = np.asarray(z30[S]).astype(np.float64); b = np.asarray(z31[S]).astype(np.float64)
c = b.copy(); mg = cls[S] == 11; c[mg] = a[mg]
B = ((2, 6), (6, 15), (15, 40))
for nm, z in (("v30", a), ("v31dev", b), ("v31dev_with_v30_margins", c)):
    print(nm, {k: round(v, 1) for k, v in F5.band_rms(z, 0.7279, B, m).items()}, "interior-only",
          {k: round(v, 1) for k, v in F5.band_rms(z, 0.7279, B, m & (ndimage.distance_transform_edt(m) > 8)).items()})
d = np.abs(b - a)
print("cells changed in the bbox:", int((d > 0).sum()), "range cells changed", int((d[m] > 0).sum()), "of", int(m.sum()))
