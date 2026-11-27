"""Locate the ruled LP-F4 valley and its connecting tributaries on the registered native sheet."""
import argparse
import json
import os
from pathlib import Path
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

FRAME='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
FEATURE='LP_trunk_795'
SOURCE='drainage/fjords/s13/carve-profiles-v1.npz'

def locate(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    here=Path(__file__).resolve().parent
    f=Path('F:/LP-terrain')
    profile_index=load_json(f/'restart/fjords/s13/carve-profiles-v1.json')
    assert file_identity(f/SOURCE)==profile_index['identity']
    tf=NativeTransform.from_json(data/FRAME)
    with np.load(f/SOURCE) as z:
        names=z['feature_id'];root=z['root_index'];off=z['feature_offsets'];xy=z['native_yx'];width=z['width_m'];plate=z['plate']
    i,=np.flatnonzero(names==FEATURE)
    family=np.flatnonzero(root==i)
    assert len(family)==76 and np.all(plate[family]==4)
    j=tf.jacobian();cells=set();members=[];start_cell=np.rint(xy[off[i]]).astype(int)
    for member in family:
        lo,hi=off[member:member+2];p=xy[lo:hi];r=width[lo:hi]/2
        members.append(dict(slot=int(member),id=str(names[member])))
        for a,b,r0,r1 in zip(p[:-1],p[1:],r[:-1],r[1:]):
            lat,_=tf.latlon(*(.5*(a+b)));ns,ew=tf.world_px_km(lat)
            A=j*np.array([ns,ew])[:,None]*1000
            # The half diagonal encloses a native cell's full footprint in the local tangent plane.
            h=.5*max(np.linalg.norm(A@np.array([1.,1.])),np.linalg.norm(A@np.array([1.,-1.])))
            margin=(max(r0,r1)+h+2.)/np.min(np.linalg.svd(A,compute_uv=False))
            low=np.floor(np.minimum(a,b)-margin).astype(int);high=np.ceil(np.maximum(a,b)+margin).astype(int)
            ys,xs=np.indices(high-low+1);q=np.column_stack((ys.ravel()+low[0],xs.ravel()+low[1]))
            delta=(q-a)@A.T;v=A@(b-a);L=np.linalg.norm(v);direct=v/max(1.e-12,L)
            z=delta@direct;cross=abs(delta[:,0]*direct[1]-delta[:,1]*direct[0])
            k=(r1-r0)/max(1.e-12,L)
            t=np.clip((z+cross*k/np.sqrt(max(1-k*k,1.e-15)))/max(1.e-12,L),0,1) if abs(k)<1 else float(k>0)
            error=np.linalg.norm(delta-np.asarray(t)[...,None]*v,axis=1)-r0-t*(r1-r0)
            cells.update(map(tuple,q[error<=h+2.]))
    cells=sorted((int(y),int(x)) for y,x in cells)
    rows={}
    for y,x in cells:rows.setdefault(y,[]).append(x)
    spans=[]
    for y,xs in rows.items():
        start=prev=xs[0]
        for x in xs[1:]:
            if x!=prev+1:spans.append([y,start,y+1,prev+1]);start=x
            prev=x
        spans.append([y,start,y+1,prev+1])
    box=[min(y for y,x in cells),min(x for y,x in cells),max(y for y,x in cells)+1,max(x for y,x in cells)+1]
    assert tuple(start_cell) in cells
    for y,x in xy[np.concatenate([np.arange(off[k],off[k+1]) for k in family])]:
        assert (int(np.rint(y)),int(np.rint(x))) in cells
    desc=dict(feature=FEATURE,root_slot=int(i),plate='LP-F4',family_members=members,bounds_yxyx=box,native_cells=len(cells),
        mouth_native_yx=xy[off[i]].tolist(),primary_head_native_yx=xy[off[i+1]-1].tolist(),source=SOURCE,source_identity=profile_index['identity'],
        locator=dict(type='bboxes',yxyx_list=spans),basis='Union of 76 full-width profiles; the half-diagonal of each native cell plus 2 m metric guard conservatively finds cells that can touch these sections. The D120 shoreline and retained fine ruling govern actual wet occupancy.')
    (out/'FOOTPRINT.json').write_text(json.dumps(desc,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args,_=p.parse_known_args()
    args.out.mkdir(parents=True,exist_ok=True);locate(args.out)
