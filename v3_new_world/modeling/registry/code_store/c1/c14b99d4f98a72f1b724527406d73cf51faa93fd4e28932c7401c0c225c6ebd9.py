"""agent_H: Earth references at a sheet window's native cells: ETOPO windows resampled to (dy, dx) km, then the same
measures as measure.py (5-cell relief, ~9 km relief, smooth share, coherence over land cells, closed depressions).
python etopo_ref.py DY DX STEP_MEAN [names...]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

AG = Path(__file__).resolve().parent
sys.path.insert(0, str(AG))
from measure import coherence  # noqa: E402

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
ET = RF / "etopo2022_windows_20260924_v1"
EDY = (1.0 / 120.0) * 111.195


def native(name, dy, dx):
    d = np.load(ET / f"{name}.npz")
    z = d["z"].astype(np.float64); lat = float(np.mean(d["lat"]))
    edx = EDY * np.cos(np.radians(lat))
    sig = (max(0.0, 0.5 * dy / EDY - 0.25), max(0.0, 0.5 * dx / edx - 0.25))
    zf = ndimage.gaussian_filter(z, sig) if max(sig) > 0 else z
    return ndimage.zoom(zf, (EDY / dy, edx / dx), order=1), (z.shape[0] * EDY, z.shape[1] * edx)


def measures(zn, dy, dx, step):
    land = zn > 0
    r5 = ndimage.maximum_filter(zn, 5) - ndimage.minimum_filter(zn, 5)
    n9 = max(5, int(round(9.0 / step)) | 1)
    r9 = ndimage.maximum_filter(zn, n9) - ndimage.minimum_filter(zn, n9)
    m = ndimage.binary_erosion(land, iterations=3, border_value=0)
    return dict(px=int(m.sum()), relief5_p10_p50_p90=[round(float(np.percentile(r5[m], q)), 1) for q in (10, 50, 90)],
                relief9km_p50=round(float(np.median(r9[m])), 1), smooth_lt10=round(float((r5[m] < 10).mean()), 4),
                coherence_land=coherence(zn, land, dy, dx), n9=n9)


if __name__ == "__main__":
    dy, dx, step = (float(v) for v in sys.argv[1:4])
    names = sys.argv[4:] or ["allegheny_plateau", "appalachian_vr", "norway_fjords", "alps", "maine_coast"]
    out = {}
    for n in names:
        zn, ext = native(n, dy, dx)
        out[n] = dict(extent_km=[round(e, 1) for e in ext], native_shape=list(zn.shape), **measures(zn, dy, dx, step))
    print(json.dumps(out, indent=1))
