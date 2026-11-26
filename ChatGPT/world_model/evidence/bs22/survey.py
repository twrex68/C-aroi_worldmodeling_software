"""Locate the off-axis interior residual in the saved sonar-covered wet interior."""
import sys
from pathlib import Path

import numpy as np
import cearoi_world_stitch_lib_v1 as tiles

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent/'si22'))
from interior import E, grid, output, save, read, sources, inventoried, score


def inputs():
    return inventoried(E/'we22','build_r1/out/JOINS.json')['records']


def run(out):
    _,chart,sonar,u,rc = sources()
    folder = E/'we22/build_r1/out'
    rec = inputs()[0]
    f,m = tiles.read_tile(folder/rec['file'])
    assert tiles.verify_committed(folder,rec,sorted(f)) == (True,'ok')
    _,_,s,t = grid(m,chart,sonar.shape)
    bed = f['shelf_bed_m']
    good = f['shelf_bed_valid'] & np.isfinite(sonar)
    peak = score(bed,sonar,good,s,t)
    assert peak == inventoried(E/'we22','check_r1/out/VERIFY.json')['fixtures']['120']['interior']['full']['after']
    across = [20,25,28,30,32,34,36,38,40,42,44,46,48,50,55]
    rows = []
    for station in (110,115,120,125,128,131,134,137,140,143,146,149,152,155,160,165,175,185,195,201,225):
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
    save(out/'DIAGNOSIS.json',dict(peak=peak,bands=bands,offsets=across,transects_model_minus_sonar_m=rows,
         neighbors=neighbors,peak_sonar_uncertainty_m=float(u[rc(*center)])))


if __name__=='__main__':
    run(output())
