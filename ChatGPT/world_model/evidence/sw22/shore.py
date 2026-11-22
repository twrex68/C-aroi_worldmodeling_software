"""Locate the shoreward residual in the saved sonar-covered wet interior."""
import sys
from pathlib import Path

import numpy as np
import cearoi_world_stitch_lib_v1 as tiles

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent/'si22'))
from interior import E, grid, output, save, read, sources, inventoried, score


def inputs():
    return inventoried(E/'si22','build_r1/out/JOINS.json')['records']


def run(out):
    _,chart,sonar,_,rc = sources()
    folder = E/'si22/build_r1/out'
    rec = inputs()[0]
    f,m = tiles.read_tile(folder/rec['file'])
    assert tiles.verify_committed(folder,rec,sorted(f)) == (True,'ok')
    _,_,s,t = grid(m,chart,sonar.shape)
    bed = f['shelf_bed_m']
    good = f['shelf_bed_valid'] & np.isfinite(sonar)
    peak = score(bed,sonar,good,s,t)
    assert peak == inventoried(E/'si22','check_r1/out/VERIFY.json')['fixtures']['120']['interior']['whole_sonar_interior']['after']
    across = [0,25,50,65,74,80,90,100,110,120,124,130,145,160,174]
    rows = []
    for station in (30,50,55,70,80,90,99,101,105,110,115,120,125,130,137,145,150,155,170):
        r,c = rc(station,np.array(across))
        rows.append([station,[round(float(bed[y,x]-sonar[y,x]),2) if good[y,x] else None for y,x in zip(r,c)]])
    bands = []
    for low,high in [(0,50),(50,100),(100,125),(125,151),(151,201),(201,250)]:
        valid = good & (s>=low) & (s<high)
        if valid.any():
            bands.append(dict(stations=[low,high],**score(bed,sonar,valid,s,t)))
    save(out/'DIAGNOSIS.json',dict(peak=peak,bands=bands,offsets=across,transects_model_minus_sonar_m=rows))

if __name__=='__main__':
    run(output())
