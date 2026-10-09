"""Scratch (2026-09-25): fjord-upland dissection metrics at equal km/px -- Norway ETOPO vs build crops.
hull deficit (grey closing over L km minus z), local relief (max - min over L km), carved share (closing_15 - z > 300 / 500 m),
over land cells above 200 m (the upland), all at KMPX isotropic."""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import c1_dem_anchors_v1 as DA
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_phys import phys
RF = Path(__file__).resolve().parents[3] / "intermediates/rf1"
KMPX = 0.9

def metrics(z, land):
    out = {}
    up = land & (z > 200.0)
    for L in (10, 30):
        n = max(3, int(round(L / KMPX)) | 1)
        clo = ndimage.grey_closing(z, size=(n, n))
        rel = ndimage.maximum_filter(z, n) - ndimage.minimum_filter(z, n)
        out[f"hull_deficit_{L}km_mean"] = round(float((clo - z)[up].mean()), 1)
        out[f"local_relief_{L}km_p50_p90"] = [round(float(np.percentile(rel[up], q)), 1) for q in (50, 90)]
    n15 = max(3, int(round(15 / KMPX)) | 1)
    c15 = ndimage.grey_closing(z, size=(n15, n15)) - z
    out["carved_share_gt300_gt500"] = [round(float((c15[up] > 300).mean()), 3), round(float((c15[up] > 500).mean()), 3)]
    out["upland_mean_p99"] = [round(float(z[up].mean()), 1), round(float(np.percentile(z[up], 99)), 1)]
    return out

def main():
    res = {}
    e = np.load(RF / "etopo2022_windows_20260924_v1/norway_fjords.npz")
    ez = DA.resample(e["z"].astype(np.float64), float(np.mean(e["lat"])), KMPX)
    res["norway_etopo"] = metrics(ez, ez > 0.0)
    for name, path, y0, x0, crop in [a.split("|") for a in sys.argv[1:]]:
        z = np.load(path, mmap_mode="r")
        cy0, cx0, ch, cw = (int(v) for v in crop.split(","))
        y0, x0 = int(y0), int(x0)
        zn = np.asarray(z[cy0 - y0:cy0 - y0 + ch, cx0 - x0:cx0 - x0 + cw], np.float64)
        P = np.load(RF / "partition_20260924_v17d_lp/lp_partition.npz")
        cl = P["cls"][cy0:cy0 + ch, cx0:cx0 + cw]; lid = P["lake_id"][cy0:cy0 + ch, cx0:cx0 + cw]
        wat = np.isin(cl, (0, 1, 2)) | (lid > 0)
        zp, wp, inside = phys(zn, wat, "lp", cy0, cx0, KMPX)
        res[name] = metrics(zp, inside & ~wp)
    print(json.dumps(res, indent=1))

main()
