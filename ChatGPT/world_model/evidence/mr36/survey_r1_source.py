"""Survey both southern upland sources, matching mountain features and original lake-entry contacts."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from cearoi_native_geom_v1 import NativeTransform
from world_model import lake_divergence as lv
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_district_window import INPUTS,grid_window,rift_window
from world_model.lp_mega_rivers import REFERENCE
from world_model.lp_terrain_bindings import LPGeologyMap
from world_model.lp_river_meanders import TRANSFORM
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent;WHOLE=[0,0,7572,8192]
EDGES=['ink-06-e01','ink-07-e01']
def counts(x):
    k,n=np.unique(x,return_counts=True)
    return dict(zip(map(str,k.tolist()),n.tolist()))

def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=root)
    source=HERE.parents[3]/REFERENCE['path'];assert file_identity(source)['sha256']==REFERENCE['sha256']
    g=load_json(source);nodes={n['id']:n for n in g['nodes']};edges={e['id']:e for e in g['edges']}
    store=Path(load_json(POLICY)['destination']);manifest=load_json(store/'releases/southern-great-lake-marked-outlet-terrain-v2.json')
    datum='drainage/southern-lake-drawn-river/ink-10-v2/ring-datum.json'
    assert file_identity(store/datum)==manifest['files'][datum]
    head=load_json(store/datum)['measurement']['lake_stage_m']
    tr=NativeTransform.from_json(root/TRANSFORM)
    part=root/INPUTS['partition'][0];assert file_identity(part)['sha256']==INPUTS['partition'][1]
    raw=[np.asarray(edges[k]['native_yx']) for k in EDGES]
    loc=[nodes[edges[k]['to_node']]['water_contact']['partition_water_yx'] for k in EDGES]
    assert all(nodes[edges[k]['from_node']]['role']=='upland_head' for k in EDGES)
    both=np.vstack([*raw,*loc]);lo=np.floor(both.min(0)-36).astype(int);hi=np.ceil(both.max(0)+37).astype(int)
    box=[*lo.tolist(),*hi.tolist()];declared.require_inside('lp',box,root=root)
    cls=grid_window(part,'cls',box);lid=grid_window(part,'lake_id',box);sea=np.isin(cls,[0,1])&(lid==0)
    labels,_=ndimage.label((cls==2)&(lid==4));idx=labels[tuple(np.array(loc[0])-lo)];lake=labels==idx
    assert idx>0 and all(lake[tuple(np.array(q)-lo)] for q in loc)
    yy,xx=np.ogrid[lo[0]:hi[0],lo[1]:hi[1]]
    bit=LPGeologyMap.load().sample(yy,xx);salt=rift_window(root/INPUTS['rift_floor'][0],box)
    result={};packet=dict(bbox=box,cls=cls,lake_ids=lid,sea=sea,lake=lake,geology=bit,rift=salt)
    for k,(edge,path,contact) in enumerate(zip(EDGES,raw,loc)):
        # Determine the *first* meeting with this registered lake while heading downstream.
        route=lv.raster_route(np.vstack([path,contact]));inlake=lake[tuple((route-lo).T)]
        stop=np.flatnonzero(inlake)[0];original=route.copy();route=route[:stop+1]
        last=route[-1].copy();bank=route[-2]
        if np.abs(bank-last).sum()==2:
            c=np.array([[last[0],bank[1]],[bank[0],last[1]]]);wet=c[lake[tuple((c-lo).T)]]
            if len(wet):route[-1]=wet[np.argmin(np.linalg.norm(wet-contact,axis=1))]
            else:
                dry=c[~lake[tuple((c-lo).T)]]
                c0=dry[np.argmin(np.linalg.norm(dry-contact,axis=1))]
                route=np.vstack([route[:-1],c0,route[-1]])
        face=(route[-2]+route[-1])*.5
        assert np.abs(route[-2]-route[-1]).sum()==1
        rr=tuple((route-lo).T);sy,sx=map(int,np.floor(path[0]+.5)-lo);rad=20
        yr,xr=np.mgrid[sy-rad:sy+rad+1,sx-rad:sx+rad+1]
        lat,_=tr.latlon(*path[0]);scale=np.asarray(tr.step_km(float(lat)))
        cc=cls[yr,xr];hills=np.isin(cc,[4,5,6])
        pos=np.column_stack([yy.ravel()+lo[0] for yy in [yr[hills]]]+[xr[hills].ravel()+lo[1]])
        near=None
        if len(pos):
            j=int(np.argmin(np.linalg.norm((pos-path[0])*scale,axis=1)));near=pos[j]
        packet['axis'+str(k)]=path;packet['route'+str(k)]=route;packet['port'+str(k)]=contact
        packet['face'+str(k)]=face;packet['old'+str(k)]=original;packet['source'+str(k)]=path[0]
        result[edge]=dict(source_native_yx=path[0].tolist(),source_class=int(cls[sy,sx]),source_geology=int(bit[sy,sx]),
            slope_feature_nearest=None if near is None else dict(native_yx=near.tolist(),class_code=int(cls[tuple(near-lo)]),
                                                               distance_km=float(np.linalg.norm((near-path[0])*scale))),
            route_classes=counts(cls[rr]),route_geology=counts(bit[rr]),route_lake_ids=counts(lid[rr]),
            occupied_rift_cells=int(salt[rr].sum()),native_route_cells=len(route),wet_witness=contact,real_lake_face=face.tolist())
    dest=args.out/'FEEDERS.npz';np.savez_compressed(dest,**packet)
    write(args.out/'GEOGRAPHY.json',dict(status='PASS',system='system-06',edges=result,lake_stage_m=head,
            registered=REFERENCE,ring_datum=file_identity(store/datum),coverage_bbox=box,source=file_identity(dest),registry=declared.record()['registry_sha256']))

if __name__=='__main__':dispatch(main)
