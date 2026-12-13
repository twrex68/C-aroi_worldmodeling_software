"""Cut the measured LP-1 spill sills along physically connected valleys, then regrade."""

import hashlib
import heapq
import os
from pathlib import Path
import tempfile

from numba import njit
import numpy as np
from scipy import ndimage as nd

from world_model.evidence.ht35.landform import neighbors
from world_model.evidence.ht35.routing import direction, fill, reach
from world_model.evidence.ph37.carve import load_controls
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE=Path(__file__).resolve().parent
RADIUS=10512070.
MOVES=np.array([[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[-1,1],[1,-1],[1,1]])


@njit
def incision(raw,sorted_surface,code,valid,lower,nb,ns,ew, threshold):
    n,h,w=raw.shape
    cut=raw.copy()
    active=valid & (sorted_surface-raw>threshold)
    order=np.argsort(sorted_surface.ravel())
    for i in range(len(order)-1,-1,-1):
        pos=order[i];k=pos//(h*w);r=pos//w%h;c=pos%w
        if not active[k,r,c]:continue
        m=code[k,r,c]
        if not m:continue
        a,b=MOVES[m-1];j,y,x=reach(k,r,c,a,b,nb,h,w,valid)
        if j<0 or not code[j,y,x]:continue
        distance=np.hypot(a*ns,b*(ew[k]+ew[j])*.5)
        source=min(cut[k,r,c]+6.,sorted_surface[k,r,c]) if sorted_surface[k,r,c]-raw[k,r,c]>threshold else cut[k,r,c]
        cap=max(lower[j,y,x],source-.00011*distance)
        cut[j,y,x]=min(cut[j,y,x],cap)
        active[j,y,x]=True
    q=[(0.,0)];q.pop()
    for k in range(n):
        for r in range(h):
            for c in range(w):
                if valid[k,r,c] and raw[k,r,c]-cut[k,r,c]>.08:
                    heapq.heappush(q,(cut[k,r,c],(k*h+r)*w+c))
    # Taper each connected cut into its valley sides. Leave free ridge terrain exact.
    while q:
        z,pos=heapq.heappop(q); k=pos//(h*w);r=pos//w%h;c=pos%w
        if cut[k,r,c]!=z:continue
        for a,b in MOVES:
            j,y,x=reach(k,r,c,a,b,nb,h,w,valid)
            if j<0 or not code[j,y,x]:continue
            d=np.hypot(a*ns,b*(ew[k]+ew[j])*.5)
            cap=max(lower[j,y,x],z+.46*d)
            if cap<cut[j,y,x]:
                cut[j,y,x]=cap
                heapq.heappush(q,(cap,(j*h+y)*w+x))
    return cut


def grade_target(target,valid,wet,nb,ns,ew,origin):
    got=fill(target-origin,valid,wet,nb,ns,ew)+origin
    got[~valid]=np.nan
    return got,direction(got,valid,wet,nb,ns,ew)


def fixtures():
    summary=[]
    for n in (153,227):
        row,col=np.indices((n,n)); at=float(n//2)
        # An oblique resistant ridge crosses a low bed and has a small saddle.
        ridge=125.*np.exp(-np.square((row-.53*n-.115*(col-at))/(.063*n)))
        ridge*=1.-.31*np.exp(-np.square((col-at-8.)/21.))
        base=36.+.145*row+.15*np.hypot(col-at,7.)+ridge
        raw=base[None,:,:]; valid=np.ones(raw.shape,bool);wet=np.zeros_like(valid)
        wet[0,0,n//2]=True;raw[wet]=0.
        nb=neighbors(np.array([[0,0]]));ns=49.915;ew=np.array([49.])
        first,codes=grade_target(raw,valid,wet,nb,ns,ew,0.)
        lower=np.maximum(0.,raw-100.);lower[wet]=0.
        trial=incision(raw,first,codes,valid,lower,nb,ns,ew,25.)
        final,rc=grade_target(trial,valid,wet,nb,ns,ew,0.)
        assert np.all(rc[~wet]>0) and not rc[wet].any() and (trial>=lower).all()
        old=float(np.max(first-raw));new=float(np.max(final-trial));assert new<old
        summary.append(dict(shape=n,old_max_fill_m=old,new_max_fill_m=new,maximum_cut_m=float((raw-trial).max()),dry=raw.size-1))
    return summary


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    fixture_checks=fixtures()
    write(args.out/'BREACH_FIXTURES.json',dict(status='PASS',checks=fixture_checks))
    policy=load_json(POLICY);store=Path(policy['destination']);fields,source_key=load_controls(store)
    previous=load_json(HERE/'route_r1/out/TERRAIN.json')
    assert previous['source_key']==source_key
    path=store/previous['restart'];assert file_identity(path)==previous['identity']
    with np.load(path) as f:
        p=f['coords'];initial=f['height'];code=f['codes']; signed=f['signed'];stamp=f['stamp'];box=f['bbox'];chart=f['chart']
        tid=int(f['terminal_index']);tr,tc=map(int,f['terminal_rc']); h,w=map(int,f['subdivision'])
    declared.require_inside('lp',box.tolist(),root=root)
    raw=np.empty_like(initial)
    for item in HERE.glob('carve_r*/out/CARVED.json'):
        part=load_json(item)
        if part['source_key']!=source_key:continue
        source=store/part['restart'];assert file_identity(source)==part['identity']
        with np.load(source) as f:raw[f['indices']]=f['height']
    origin=float(raw[tid,tr,tc]);lat,_,dy,dx=chart
    ns=RADIUS*np.radians(dy);ew=RADIUS*np.radians(dx)*np.cos(np.radians(lat-p[:,0]*h*dy))
    valid=np.isfinite(initial);wet=np.zeros_like(valid);wet[tid,tr,tc]=True
    local=p-box[:2]; centers=fields['background'][tuple(local.T)]
    lower=np.minimum(raw,np.broadcast_to(np.maximum(origin+.01,centers-94.)[:,None,None],raw.shape))
    lower[tid,tr,tc]=origin
    rp,cp=np.indices((h,w)); yp=(rp+.5)/h-.5;xp=(cp+.5)/w-.5
    for k in np.flatnonzero(signed):
        lower[k]=nd.map_coordinates(fields['background'],[local[k,0]+yp,local[k,1]+xp],order=1)-99.8
    peak=int(np.flatnonzero((p==fields['peak_yx']).all(axis=1)).item())
    lower[peak,h//2,w//2]=fields['peak_target_m']
    nb=neighbors(p)
    cut=incision(raw,initial,code,valid,lower,nb,ns,ew,25.)
    final,recv=grade_target(cut,valid,wet,nb,ns,ew,origin)
    status=valid&~wet
    assert np.all(recv[status]>0) and not recv[~status].any()
    assert final[peak,h//2,w//2]==fields['peak_target_m']==np.nanmax(final)
    assert np.count_nonzero(final==fields['peak_target_m'])==1 and final[tid,tr,tc]==origin
    residual=np.concatenate([(final[k]-nd.map_coordinates(fields['background'],[local[k,0]+yp,local[k,1]+xp],order=1)).ravel()
                             for k in np.flatnonzero(signed)])
    assert residual.min()>=-100.001 and residual.max()<=100.001
    band=abs(fields['stamp_signed_depth'][tuple(local.T)])<=4.
    raise_by=final-cut;lower_by=raw-cut
    values=dict(dry=int(status.sum()),effective_peak_m=fields['peak_target_m'],exact_receiver_ground_m=origin,
                minmax_signed_relative_m=[float(residual.min()),float(residual.max())],
                former_fill_over_10m=previous['fill_over_10m'],remaining_fill_over_10m=int(np.count_nonzero(raise_by>10.)),
                remaining_ring_maximum_fill_m=float(raise_by[band].max()),maximum_ring_cut_m=float(lower_by[band].max()),
                cut_over_10m=int(np.count_nonzero(lower_by>10.)),cut_over_100m=int(np.count_nonzero(lower_by>100.)),
                current_ground_comparison_p50_p90_p99_m=np.percentile((final-raw)[status],[50,90,99]).tolist(),
                signed_samples_cut_over_1m=int(np.count_nonzero(lower_by[signed!=0]>1.)),
                total_native_raw_lattice=previous['dry'])
    write(args.out/'REPAIR_CHECK.json',values)
    assert values['remaining_fill_over_10m']<values['former_fill_over_10m']
    key=hashlib.sha256((source_key+file_identity(HERE/'repair.py')['sha256']).encode()).hexdigest()[:12]
    name=f'restart/hill-country/19-58-and-19-59-{key}/terrain-and-drainage.npz'
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder);packet=tmp/'terrain.npz'
        np.savez_compressed(packet,coords=p,height=final,codes=recv,signed=signed,stamp=stamp,bbox=box,
                           terminal_index=tid,terminal_rc=[tr,tc],chart=chart,subdivision=[h,w])
        identity=file_identity(packet)
        receipt=publish(store,f'lp-d111-paired-hills-{key}-drainage',{name:(packet,identity)},values,policy,tmp)
    write(args.out/'TERRAIN.json',dict(status='PASS',source_key=key,restart=name,identity=identity,release=receipt,
          curved_control=previous['curved_control'],max_pitch_m=previous['max_pitch_m'],**values))


if __name__=='__main__':dispatch(main)
