"""Exact source and working chart bindings for the 763 and 795 specialist sites."""
import os,sys
from pathlib import Path

import numpy as np
import rasterio
from scipy import ndimage as nd

HERE=Path(__file__).resolve().parent
EV=HERE.parent
for path in (EV/'ma33',EV/'fs34',EV/'fa33'):
    sys.path.insert(0,str(path))
from build import SIZE,NO,PITCH,STORE,MASTER,APPROVED,POLICY,previous,write,NATIVE
from sites import dispatch,save,signed_profiles,FRAME,verify_production_inputs
from canonical import canonical_profiles
from regional_support import shelf
from regional import completed
from fine import District
from faces import DIRECTIONS
from chart import project
from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.fs34 import join as mixed
from world_model.evidence.fs34 import verify as check
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.lp_production_store import publish

KEYS={'763':(81,50),'795':(-98,67)}


def sources():
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    p=load_json(EV/'fa33/sites_r2/out/SITES.json');verify_production_inputs(p)
    tf=NativeTransform.from_json(root/FRAME)
    with np.load(root/NATIVE) as raw:region=District(root,tf,raw['cls'],raw['lake_id'])
    raw=signed_profiles();canon,excluded,ident=canonical_profiles()
    candidates=load_json(EV/'fs34/join_r2/out/BUILT.json')['products']
    candidates={tag:next(v for v in candidates if tuple(v['tile'])==rc) for tag,rc in KEYS.items()}
    for rec in candidates.values():
        yy,xx=np.rint(rec['native_yx']).astype(int)
        declared.require_inside('lp',[int(yy-24),int(xx-24),int(yy+25),int(xx+25)],root=root)
        mf=load_json(STORE/rec['staged_release'])
        for key in ('terrain','ownership','candidate_restart'):
            assert file_identity(STORE/rec[key])==mf['files'][rec[key]]
    current,held,_=completed(declared.record()['registry_sha256'])
    return candidates,raw,canon,ident,tf,region,current


def slice_chart(rec,region):
    with rasterio.open(STORE/rec['terrain']) as ds,rasterio.open(STORE/MASTER) as master,rasterio.open(load_json(APPROVED)['terrain']) as ref:
        d=ds.read();aff=ds.transform;crs=ds.crs
        base=previous(master,aff,(SIZE,SIZE))
        sheet=shelf(STORE,aff,(SIZE,SIZE),ds.crs);s=sheet[0]!=NO;base[:,s]=sheet[:,s]
        refdata=previous(ref,aff,(SIZE,SIZE))
    land,detailed=region.window(aff,(SIZE,SIZE))
    with np.load(STORE/rec['ownership']) as pack:masks={k:pack[k] for k in pack}
    return d,aff,crs,base,refdata,land,detailed,masks


def station_cells(name,profiles,tf,aff,maximum_level=-1.):
    index=int(np.flatnonzero(profiles['feature_id']==name).item())
    first,last=profiles['feature_offsets'][index:index+2]
    y,x,_=project(*tf.latlon(*profiles['native_yx'][first:last].T))
    lengths=profiles['chainage_m'][first:last];bed=profiles['floor_m'][first:last]
    stations=np.unique(np.r_[lengths,np.arange(0.,lengths[-1],25.)])
    xx=50.*np.interp(stations,lengths,x);yy=-50.*np.interp(stations,lengths,y)
    r=np.floor((aff.f-yy)/50.).astype(int);c=np.floor((xx-aff.c)/50.).astype(int)
    z=np.interp(stations,lengths,bed)
    inside=(r>=1)&(c>=1)&(r<SIZE-1)&(c<SIZE-1)&(z<maximum_level)
    return r[inside],c[inside],z[inside],stations[inside]


def routing_limit(d,base,old_dry):
    existing=base[0]!=NO;center=d[0,1:-1,1:-1]
    best=np.zeros(center.shape);new=np.zeros_like(best);touch=np.zeros(center.shape,bool)
    for dr in (-1,0,1):
        for dc in (-1,0,1):
            if not (dr or dc):continue
            ix=np.s_[1+dr:SIZE-1+dr,1+dc:SIZE-1+dc]
            span=50*np.hypot(dr,dc)
            best=np.maximum(best,np.where(existing[ix],(center-base[0][ix])/span,0.))
            visited=(~existing[ix])&(d[0][ix]!=NO)
            new=np.maximum(new,np.where(visited,(center-d[0][ix])/span,0.))
            touch|=visited
    target=old_dry[1:-1,1:-1]&touch
    return int(target.sum()),int((target&(new>best+1.e-7)).sum())
