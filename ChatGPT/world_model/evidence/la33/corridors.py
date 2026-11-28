"""Reserve the realized 50 m river courses where they approach a signed inland parcel."""
import argparse
import os
from pathlib import Path
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.evidence.la33.location import HERE,WHOLE,POLICY,write

MAIN='drainage/drawn-rivers/9c360b7a47a1/plain-river-courses-50m.npz'
OUTLETS='drainage/northeastern-lake/fine-grades-v1/both-marked-outlet-grades-50m.npz'


def intersects(first,last,box,buffer_native=0.):
    a,b,c,d=np.asarray(box,float)-.5
    lower=np.array([a,b])-buffer_native
    upper=np.array([c,d])+buffer_native
    near=(np.maximum(first,last)>=lower).all(axis=1)&(np.minimum(first,last)<=upper).all(axis=1)
    if not near.any():
        return False
    p=first[near];v=last[near]-p
    low=np.zeros(len(p));high=np.ones(len(p))
    for axis in (0,1):
        delta=v[:,axis]
        moving=delta!=0
        a,b=np.zeros(len(p)),np.ones(len(p))
        a[moving]=(lower[axis]-p[moving,axis])/delta[moving]
        b[moving]=(upper[axis]-p[moving,axis])/delta[moving]
        low=np.maximum(low,np.minimum(a,b))
        high=np.minimum(high,np.maximum(a,b))
    return bool(np.any(low<=high))


def main(out,plan=None):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=data)
    store=Path(load_json(POLICY)['destination'])
    checked_sha(data/TRANSFORM,TRANSFORM_SHA)
    tr=NativeTransform.from_json(data/TRANSFORM)
    assert file_identity(store/MAIN)['sha256']=='9c360b7a47a1ccfe2c65a83251e511d948f6cec748899c824b263751f978856c'
    assert file_identity(store/OUTLETS)['sha256']=='8bf8e8eefae6586a4108888f4162b532deda2357ab3b5b50310dc21a69398d67'
    controls=[]
    with np.load(store/MAIN) as packet:
        yx=packet['native_yx'];off=packet['offsets']
        for start,stop in zip(off[:-1],off[1:]):
            pts=yx[start:stop]
            controls.append((pts[:-1],pts[1:]))
    with np.load(store/OUTLETS) as packet:
        for start,stop in zip(packet['offsets'][:-1],packet['offsets'][1:]):
            stage=packet['stations'][start:stop]
            lat0,lon0=tr.latlon(0,0);lat1,lon1=tr.latlon(1,1)
            pts=np.column_stack([(stage[:,1]-lat0)/(lat1-lat0),(stage[:,2]-lon0)/(lon1-lon0)])
            controls.append((pts[:-1],pts[1:]))
    sites=load_json(plan or HERE/'survey_r1/out/CONTACTS.json')['contacts']
    hits={};near={}
    for site in sites:
        box=site['owner']
        exact=[];buffered=[]
        for index,(first,last) in enumerate(controls):
            if intersects(first,last,box,1.):
                buffered.append(index)
                if intersects(first,last,box):
                    exact.append(index)
        if exact:hits[site['id']]=exact
        if buffered:near[site['id']]=buffered
    out.mkdir(exist_ok=True,parents=True)
    write(out/'COURSES.json',dict(registered_parcels=len(sites),parts=len(controls),segments=sum(len(a) for a,b in controls),
        exact=hits,within_one_native_cell=near,main_source=file_identity(store/MAIN),
        divergent_outlets_source=file_identity(store/OUTLETS)))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args();args.out.mkdir(exist_ok=True,parents=True)
    try:main(args.out)
    except Exception:
        import traceback
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
