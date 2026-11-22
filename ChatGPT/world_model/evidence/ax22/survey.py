"""Locate the near-axis interior residual in the saved sonar-covered wet interior."""
import sys
from pathlib import Path

import numpy as np
import cearoi_world_stitch_lib_v1 as tiles

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent/'si22'))
from interior import E, grid, output, save, read, sources, inventoried, score


def inputs():
    return inventoried(E/'bs22','build_r2/out/JOINS.json')['records']


def run(out):
    _,chart,sonar,u,rc = sources()
    folder = E/'bs22/build_r2/out'
    rec = inputs()[0]
    f,m = tiles.read_tile(folder/rec['file'])
    assert tiles.verify_committed(folder,rec,sorted(f)) == (True,'ok')
    _,_,s,t = grid(m,chart,sonar.shape)
    bed = f['shelf_bed_m']
    good = f['shelf_bed_valid'] & np.isfinite(sonar)
    peak = score(bed,sonar,good,s,t)
    assert peak == inventoried(E/'bs22','check_r2/out/VERIFY.json')['fixtures']['120']['interior']['full']['after']
    across = [-8,-5,-2,0,1,2,3,4,5,7,10,15,20]
    rows = []
    for station in (130,134,136,137,138,139,140,141,142,143,144,145,148,151,155):
        r,c = rc(station,np.array(across))
        rows.append([station,[round(float(bed[y,x]-sonar[y,x]),2) if good[y,x] else None for y,x in zip(r,c)]])
    bands = []
    for low,high in [(0,50),(50,100),(100,125),(125,151),(151,201),(201,250)]:
        valid = good & (s>=low) & (s<high)
        if valid.any():
            bands.append(dict(stations=[low,high],**score(bed,sonar,valid,s,t)))
    center = (peak['along_m'],peak['across_m'])
    radius = np.hypot(s-center[0],t-center[1])
    neighbors = []
    for low,high in [(0,1.5),(1.5,3),(3,5),(5,8)]:
        mask = good & (radius>=low) & (radius<high)
        residual = (bed-sonar)[mask]
        neighbors.append(dict(radius_m=[low,high],n=len(residual),min_m=float(residual.min()),
                      max_m=float(residual.max()),median_m=float(np.median(residual)),
                      median_sonar_uncertainty_m=float(np.median(u[mask]))))
    r,c = rc(*center)
    patch = np.s_[r-4:r+5,c-4:c+5]
    neighborhood = np.where(good[patch],bed[patch]-sonar[patch],np.nan)
    native = [[float(v) if np.isfinite(v) else None for v in line] for line in neighborhood]
    save(out/'DIAGNOSIS.json',dict(peak=peak,bands=bands,offsets=across,transects_model_minus_sonar_m=rows,
         native_patch_m=native,rc=[int(r),int(c)],neighbors=neighbors,peak_sonar_uncertainty_m=float(u[rc(*center)])))


if __name__=='__main__':
    run(output())
