"""Bound local river-side transitions to accepted lake support cells."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run

PROFILE=PKG/'profiles/saral_mouth_aprons_v1.json'

def worker(report):
    p=load_json(PROFILE)
    for row in p['inputs'].values():assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    candidate=load_json(ROOT/p['inputs']['sections']['path'])
    with np.load(ROOT/candidate['payload']['path'],allow_pickle=False) as a:line=a['native_yx']
    mouths=[]
    for slug,index in [('saral',0),('carrand',-1)]:
        rec=load_json(ROOT/p['inputs'][slug]['path'])
        with np.load(ROOT/rec['payload']['path'],allow_pickle=False) as a:
            y=a['cell_y']+rec['origin_native_yx'][0];x=a['cell_x']+rec['origin_native_yx'][1]
            use=(abs(y-line[index,0])<=10)&(abs(x-line[index,1])<=10)
            cells=np.c_[y[use],x[use],rec['surface_m']-a['depth_m'][use]].tolist()
        mouths.append(dict(lake=slug,code=rec['code'],water_m=rec['surface_m'],native_centre_yx=line[index].tolist(),cells_y_x_bed_m=cells))
    control=report.parent/'SARAL_MOUTH_APRONS_v1.json'
    data=dict(schema='saral-mouth-aprons-v1',inputs=p['inputs'],blend_length_km=p['blend_length_km'],mouths=mouths,
        geometry='Exact accepted nearest-native-cell footprints. Distance to their rectangular edges uses local spherical row/column metric; no footprint or lake value changes.',
        method='On new Saral river water only, smoothstep blends water and bed toward the nearest accepted lake-cell value over 2 km. Bank-source minimum shifts by the local water correction. Old water/island fields always win.',
        scope='Local interface fitting; preserves all accepted lake samples and river geometry. Existing between-lake-cell bed steps remain a separate subgrid reconstruction issue.',
        full_terrain_adopted=False,hydraulics_computed=False)
    write_new_json(control,data);write_new_json(report,dict(passed=True,control={'path':control.relative_to(ROOT).as_posix(),**file_identity(control)},mouth_cells={r['lake']:len(r['cells_y_x_bed_m']) for r in mouths}))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
