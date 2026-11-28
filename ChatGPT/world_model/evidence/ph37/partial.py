"""Grade both signed hill parcels on ordinary land alone to the exact inherited fjord approach."""

import hashlib
import os
from pathlib import Path
import tempfile

import numpy as np
from scipy import ndimage as nd

from world_model.evidence.ht35.landform import neighbors
from world_model.evidence.ph37.carve import load_controls
from world_model.evidence.ph37.repair import grade_target
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE=Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination']);fields,key=load_controls(store)
    box=fields['bbox'];declared.require_inside('lp',box.tolist(),root=root)
    terminal=fields['terminal']; original=fields['dry']|terminal
    ordinary=(fields['dry'] & (fields['rough']==0) & ~fields['stamp'])|terminal
    labels,_=nd.label(ordinary); outlet_id=labels[terminal].item(); assert outlet_id
    keep=labels==outlet_id
    coverage={str(q):int(np.count_nonzero(keep&(fields['signed']==q))) for q in (58,59)}
    assert coverage=={'58':1819,'59':2801},coverage
    coords_full=np.argwhere(original)+box[:2]
    connected=keep[tuple((coords_full-box[:2]).T)];p=coords_full[connected]
    native=np.flatnonzero(connected);recorded=np.full(len(connected),-1,int);recorded[native]=np.arange(len(native))
    h,w=map(int,fields['subdivision']); sample=np.empty((len(p),h,w),float)
    snap=[]
    for job in HERE.glob('carve_r*/out/CARVED.json'):
        report=load_json(job)
        if report['source_key']!=key:continue
        payload=store/report['restart']; assert file_identity(payload)==report['identity']
        with np.load(payload) as f:
            ix=f['indices'];use=recorded[ix]>=0;sample[recorded[ix[use]]]=f['height'][use]
        snap.append(report['identity'])
    assert len(snap)==8 and np.isfinite(sample).all()
    local=tuple((p-box[:2]).T); signed=fields['signed'][local]
    assert not fields['rough'][local].any() and not fields['stamp'][local].any()
    tid=int(np.flatnonzero(terminal[local]).item());tr,tc=map(int,fields['terminal_rc'])
    origin=float(fields['terminal_ground']);assert sample[tid,tr,tc]==origin
    valid=np.ones(sample.shape,bool);valid[tid]=False;valid[tid,tr,tc]=True
    wet=np.zeros_like(valid);wet[tid,tr,tc]=True
    lat,lon,dy,dx=map(float,fields['chart']);radius=10512070.
    ns=radius*np.radians(dy);ew=radius*np.radians(dx)*np.cos(np.radians(lat-p[:,0]*h*dy))
    final,code=grade_target(sample,valid,wet,neighbors(p),ns,ew,origin)
    dry=valid&~wet;assert np.all(code[dry]>0) and final[tid,tr,tc]==origin
    ry,rx=np.indices((h,w));yr=(ry+.5)/h-.5;xr=(rx+.5)/w-.5
    results={};fill=final-sample
    for q in (58,59):
        use=signed==q
        residual=[]
        for i in np.flatnonzero(use):
            y,x=p[i]-box[:2];m=nd.map_coordinates(fields['background'],[y+yr,x+xr],order=1)
            residual.append((final[i]-m).ravel())
        lo,hi=(float(a) for a in (np.min(residual),np.max(residual)))
        results[f'19/{q}']=dict(native=int(use.sum()),fine_samples=int(use.sum()*h*w),residual_m=[lo,hi],
                             fill_maximum_m=float(fill[use].max()),fill_over_1m=int(np.count_nonzero(fill[use]>1.)))
    summary=dict(physical_scope='Only the complete signed hills and ordinary connecting ground',
                 dry=int(dry.sum()),outlet_ground_m=origin,signed=results,
                 adjoining_dry=int(np.count_nonzero(signed==0)*h*w-h*w),maximum_fill_m=float(fill[dry].max()),
                 all_fills_over_10m=int(np.count_nonzero(fill[dry]>10.)),max_pitch_m=max(ns,float(ew.max())),
                 preserved_base_registry=declared.record()['registry_sha256'])
    write(args.out/'PARTIAL_CHECK.json',summary)
    assert all(v['residual_m'][0]>=-100.001 and v['residual_m'][1]<=100.001 for v in results.values())
    newkey=hashlib.sha256((key+file_identity(HERE/'partial.py')['sha256']).encode()).hexdigest()[:12]
    name=f'restart/hill-country/19-58-and-19-59-ordinary-{newkey}/terrain-and-drainage.npz'
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder);payload=tmp/'terrain.npz'
        np.savez_compressed(payload,coords=p,height=final,codes=code,signed=signed,stamp=np.zeros(len(p),bool),bbox=box,
                            terminal_index=tid,terminal_rc=[tr,tc],chart=[lat,lon,dy,dx],subdivision=[h,w])
        identity=file_identity(payload)
        receipt=publish(store,f'lp-d111-paired-ordinary-hills-{newkey}-drainage',{name:(payload,identity)},summary,policy,tmp)
    write(args.out/'TERRAIN.json',dict(status='PASS',source_key='ordinary-'+newkey,restart=name,identity=identity,release=receipt,
          curved_control=None,**summary))


if __name__=='__main__':dispatch(main)
