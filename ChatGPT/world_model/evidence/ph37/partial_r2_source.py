"""Open the residual 19/59 ordinary-ground pockets by their local rounded spill outlets."""

import hashlib
import os
from pathlib import Path
import tempfile

import numpy as np
from scipy import ndimage as nd

from world_model.evidence.ht35.landform import neighbors
from world_model.evidence.lh37.mountain_spills import locate_pools, round_outlets, trace_cuts
from world_model.evidence.ph37.carve import load_controls
from world_model.evidence.ph37.repair import grade_target
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE=Path(__file__).resolve().parent
MOVES=np.array([(0,0),(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)])


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination']);fields,full_key=load_controls(store)
    base=load_json(HERE/'partial_r1/out/TERRAIN.json');source=store/base['restart'];assert file_identity(source)==base['identity']
    with np.load(source) as f:
        p=f['coords'];z=f['height'];rc=f['codes'];signed=f['signed'];box=f['bbox'];chart=f['chart']
        tid=int(f['terminal_index']);tr,tc=map(int,f['terminal_rc']);h,w=map(int,f['subdivision'])
    declared.require_inside('lp',box.tolist(),root=root)
    native=np.full(fields['dry'].shape,-1,int);native[tuple((p-box[:2]).T)]=np.arange(len(p))
    raw=np.empty_like(z)
    for f in HERE.glob('carve_r*/out/CARVED.json'):
        report=load_json(f)
        if report['source_key']!=full_key:continue
        path=store/report['restart'];assert file_identity(path)==report['identity']
        with np.load(path) as packet:
            q=packet['coords']-box[:2];ids=native[tuple(q.T)];take=ids>=0;raw[ids[take]]=packet['height'][take]
    valid=np.isfinite(z);wet=np.zeros_like(valid);wet[tid,tr,tc]=True
    lat,_,dy,dx=chart; radius=10512070.;step=fields['step_km']
    ns=radius*np.radians(dy);ew=radius*np.radians(dx)*np.cos(np.radians(lat-p[:,0]*h*dy))
    ry,rx=np.indices((h,w));row=(ry+.5)/h-.5; col=(rx+.5)/w-.5
    yx=tuple((p-box[:2]).T); outer=nd.distance_transform_edt(fields['signed']!=59,sampling=step)[yx]
    allowed=(outer<=11.)&(signed!=58);allowed[tid]=False
    origins,description=locate_pools(raw,z,p,allowed)
    cuts=trace_cuts(raw,z,rc,p,wet,allowed,origins,ns,ew,MOVES)
    assert cuts and all(allowed[k] for k,r,c in cuts)
    geo=dict(bbox=box,regional=fields['background']-99.8)
    nb=neighbors(p); origin=float(fields['terminal_ground']); dry=valid&~wet
    trials=[];winner=None
    for width in (.93,1.17):
        extra,checks=round_outlets(raw,p,geo,cuts,allowed,row,col,width,~allowed,step)
        fitted,receiver=grade_target(extra,valid,wet,nb,ns,ew,origin)
        assert np.all(receiver[dry]>0) and fitted[tid,tr,tc]==origin
        repair=fitted-extra;trial=dict(checks,width_scale=width,all_over_10m=int(np.count_nonzero(repair>10.)),
                                      east_over_10m=int(np.count_nonzero(repair[signed==59]>10.)),
                                      east_max_m=float(repair[signed==59].max()),all_max_m=float(repair[dry].max()))
        trials.append(trial)
        if winner is None or trial['all_over_10m']<winner[0]['all_over_10m']:winner=(trial,fitted,receiver)
    choice,final,code=winner
    sizes={}
    for q in (58,59):
        delta=[]
        for k in np.flatnonzero(signed==q):
            a,b=p[k]-box[:2];delta.append((final[k]-nd.map_coordinates(fields['background'],[a+row,b+col],order=1)).ravel())
        residual=[float(np.min(delta)),float(np.max(delta))]
        sizes[f'19/{q}']=dict(fine_samples=int(np.count_nonzero(signed==q)*h*w),height_relative_m=residual)
    summary=dict(dry=int(dry.sum()),outlet_ground_m=origin,signed=sizes,previous_unfilled=base['identity'],pools=description,
                 current_partial_geometry='Ordinary terrain and both full D-111 signed hill masks',trials=trials,selected=choice,
                 max_pitch_m=base['max_pitch_m'])
    write(args.out/'PARTIAL_REFINE.json',summary)
    assert all(item['height_relative_m'][0]>=-100.001 and item['height_relative_m'][1]<=100.001 for item in sizes.values())
    key=hashlib.sha256((base['identity']['sha256']+file_identity(HERE/'partial_refine.py')['sha256']).encode()).hexdigest()[:12]
    name=f'restart/hill-country/19-58-and-19-59-ordinary-{key}/terrain-and-drainage.npz'
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder); data=tmp/'terrain.npz'
        np.savez_compressed(data,coords=p,height=final,codes=code,signed=signed,stamp=np.zeros(len(p),bool),bbox=box,
                           terminal_index=tid,terminal_rc=[tr,tc],chart=chart,subdivision=[h,w])
        marker=tmp/'rounded-outlet-controls.npz';indices=np.array(list(cuts));np.savez_compressed(marker,coords=p,cut_indices=indices,
          depth_m=np.asarray([cuts[pos] for pos in cuts]),terrain_input_sha256=base['identity']['sha256'])
        curve=f'drainage/hill-country/19-58-and-19-59-ordinary-{key}/rounded-outlet-controls.npz'
        identity=file_identity(data)
        receipt=publish(store,f'lp-d111-paired-ordinary-hills-{key}-drainage',
                        {name:(data,identity),curve:(marker,file_identity(marker))},summary,policy,tmp)
    write(args.out/'TERRAIN.json',dict(status='PASS',source_key='ordinary-'+key,restart=name,identity=identity,release=receipt,
          curved_control=curve,**summary))


if __name__=='__main__':dispatch(main)
