"""Inspect exact physical cut and the native donor/shore contacts."""
import argparse,json,os
from pathlib import Path
import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.lp_terrain_bindings import checked_sha
from world_model.lp_district_window import INPUTS,grid_window
from world_model.lp_river_meanders import TRANSFORM

HERE=Path(__file__).resolve().parent
def run(out):
    data=Path(os.environ['CEAROI_ROOT'])
    p=HERE/'census_r1/out/BASIN.npz'
    checked_sha(p,'311069629a6ea895fc9ff5d64afe998b9977283fd036b7ecfb76877d1de2bbd4')
    with np.load(p) as f:
        xy=f['native_yx']
        sea=f['native_ocean_yx']
        rec=f['native_receiver_yx']
        datum=f['regional_datum_m']
    a,b=xy.min(axis=0)-3
    c,d=xy.max(axis=0)+4
    box=list(map(int,[a,b,c,d]))
    declared.require_inside('lp',box,root=data)
    cls=grid_window(data/INPUTS['partition'][0],'cls',box)
    body=np.zeros(cls.shape,bool)
    body[xy[:,0]-a,xy[:,1]-b]=True
    halo=ndimage.binary_dilation(body,structure=np.ones((3,3)))&~body
    contact=halo&(cls==0)
    outrows=[]
    for i,row in enumerate(cls):
        outrows.append(''.join('X' if np.array_equal([i+a,j+b],sea) else 'A' if body[i,j] else '~' if k==0 else '.' if k==12 else '+' for j,k in enumerate(row)))
    tr=NativeTransform.from_json(data/TRANSFORM)
    lat=tr.latlon(*sea)[0]
    data=dict(scope=box,native_display=outrows,native_cell_pitches_km=list(map(float,tr.step_km(lat))),native_marine_adjacent_yx=(np.argwhere(contact)+[a,b]).tolist(),
        donors=xy[np.all(rec==sea,axis=1)].tolist(),native_first_last_m=[float(datum.min()),float(datum.max())],
        ovals=[dict(yx=p.tolist(),z=float(v)) for p,v in zip(xy,datum)])
    (out/'PROFILE.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):p.add_argument('--'+k,required=True,type=Path)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    run(args.out)
