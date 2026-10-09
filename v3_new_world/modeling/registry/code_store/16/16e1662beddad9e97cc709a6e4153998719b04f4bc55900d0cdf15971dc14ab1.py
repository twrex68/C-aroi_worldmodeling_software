"""Scratch (2026-09-26): a copy of a Stage C field whose DISSECTED-family range start is flattened toward its local base,
so the Stage D network forms on a gentle surface while the uplift builds the relief (the dendritic-start test on ET-R07).

    python make_flat_start_field.py <field dir> <slug> <partition> <out dir> <alpha> [family=3]
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")

fld, slug, part, out, alpha = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4]), float(sys.argv[5])
fcode = int(sys.argv[6]) if len(sys.argv) > 6 else 3
out.mkdir(parents=True, exist_ok=False)
F = np.load(fld / f"{slug}_uplift_field.npz")
arrs = {k: F[k] for k in F.files}
cls = np.load(RF / part / f"{slug}_partition.npz")["cls"]
zs = arrs["z_start"].astype(np.float64)
sel = (arrs["family"] == fcode) & np.isin(cls, (4, 5)) & ~arrs["protect"].astype(bool)
# the local base: a smooth lower envelope of the start (min over ~40 px, then smoothed)
base = ndimage.gaussian_filter(ndimage.minimum_filter(zs, size=41), 10)
base = np.minimum(base, zs)
znew = zs.copy()
znew[sel] = base[sel] + alpha * (zs[sel] - base[sel])
arrs["z_start"] = znew.astype(arrs["z_start"].dtype)
np.savez(out / f"{slug}_uplift_field.npz", **arrs)
shutil.copy(fld / f"{slug}_uplift_table.json", out / f"{slug}_uplift_table.json")
rep = dict(source=str(fld), alpha=alpha, family=fcode, px=int(sel.sum()),
           start_mean_before=round(float(zs[sel].mean()), 1), start_mean_after=round(float(znew[sel].mean()), 1))
(out / "flat_start.json").write_text(json.dumps(rep, indent=1))
print(rep)
