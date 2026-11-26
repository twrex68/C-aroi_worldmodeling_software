"""Locate the outer wet-edge residual in the saved sonar-covered wet interior."""
import sys
from pathlib import Path

import numpy as np
import cearoi_world_stitch_lib_v1 as tiles

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent/'si22'))
from interior import E, grid, output, save, read, sources, inventoried, score


def inputs():
    return inventoried(E/'sw22','build_r1/out/JOINS.json')['records']


def run(out):
    _,chart,sonar,_,rc = sources()
    folder = E/'sw22/build_r1/out'
    rec = inputs()[0]
    f,m = tiles.read_tile(folder/rec['file'])
    assert tiles.verify_committed(folder,rec,sorted(f)) == (True,'ok')
    _,_,s,t = grid(m,chart,sonar.shape)
    bed = f['shelf_bed_m']
    good = f['shelf_bed_valid'] & np.isfinite(sonar)
    peak = score(bed,sonar,good,s,t)
    assert peak == inventoried(E/'sw22','check_r1/out/VERIFY.json')['fixtures']['120']['interior']['full']['after']
    across = [125,145,150,155,160,165,170,174,175,176,180]
    rows = []
    for station in (149,150,151,155,160,165,170,175,180,185,190,195,199,201):
        r,c = rc(station,np.array(across))
        rows.append([station,[round(float(bed[y,x]-sonar[y,x]),2) if good[y,x] else None for y,x in zip(r,c)]])
    bands = []
    for low,high in [(0,50),(50,100),(100,125),(125,151),(151,201),(201,250)]:
        valid = good & (s>=low) & (s<high)
        if valid.any():
            bands.append(dict(stations=[low,high],**score(bed,sonar,valid,s,t)))
    control = m['shelf_interior']['sections'][0]
    p = m['pitch_m']
    nearest_edge_pixel = rc(control['station_m'],3.5*p)
    y,x = nearest_edge_pixel
    save(out/'DIAGNOSIS.json',dict(peak=peak,bands=bands,offsets=across,transects_model_minus_sonar_m=rows,
        previous_section=control,previous_edge_probe=dict(along_m=float(s[y,x]),across_m=float(t[y,x]),
        bed_valid=bool(f['shelf_bed_valid'][y,x]),sonar_finite=bool(np.isfinite(sonar[y,x])),
        native_label=int(f['shelf_native_index'][y,x]))))

if __name__=='__main__':
    run(output())
