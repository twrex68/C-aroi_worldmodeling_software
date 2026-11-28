"""Diagnose lowest-earthwork routes on the raised raw terrain before touching its relief."""

import heapq
import os
from pathlib import Path

from numba import njit
import numpy as np

from world_model.evidence.ht35.landform import neighbors
from world_model.evidence.ht35.routing import reach
from world_model.evidence.ph37.carve import load_controls
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE=Path(__file__).resolve().parent
MOVES=np.array([[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[-1,1],[1,-1],[1,1]])


@njit
def least_loss(raw,valid,nb,ns,ew,outlet,heads):
    n,h,w=raw.shape; cells=n*h*w
    cost=np.full(cells,np.inf);parent=np.full(cells,-1,np.int32)
    picked=np.zeros(cells,np.bool_);picked[heads]=True
    count=len(heads);cost[outlet]=0.
    q=[(0.,outlet)]
    while q and count:
        price,p=heapq.heappop(q)
        if price!=cost[p]:continue
        if picked[p]:count-=1
        k,r,c=p//(h*w),p//w%h,p%w
        for a,b in MOVES:
            j,y,x=reach(k,r,c,a,b,nb,h,w,valid)
            if j<0:continue
            v=(j*h+y)*w+x
            distance=np.hypot(a*ns,b*(ew[k]+ew[j])*.5)
            raise_in_downstream_direction=max(0.,raw[k,r,c]-raw[j,y,x])
            estimate=price+.007*distance+4.*raise_in_downstream_direction
            if estimate<cost[v]:
                cost[v]=estimate;parent[v]=p;heapq.heappush(q,(estimate,v))
    if count:raise ValueError('Raised terrain guard isolated a diagnostic start')
    return parent,cost[heads]


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination']);fields,key=load_controls(store)
    state=load_json(HERE/'route_r1/out/TERRAIN.json');assert state['source_key']==key
    path=store/state['restart'];assert file_identity(path)==state['identity']
    with np.load(path) as f:
        p=f['coords']; box=f['bbox'];chart=f['chart'];valid=np.isfinite(f['height'])
        tid=int(f['terminal_index']);tr,tc=map(int,f['terminal_rc']);h,w=map(int,f['subdivision'])
    declared.require_inside('lp',box.tolist(),root=root)
    raw=np.empty(valid.shape,float)
    for item in HERE.glob('carve_r*/out/CARVED.json'):
        record=load_json(item)
        if record['source_key']!=key:continue
        path=store/record['restart'];assert file_identity(path)==record['identity']
        with np.load(path) as f:raw[f['indices']]=f['height']
    index={tuple(q):k for k,q in enumerate(p)}
    data=load_json(HERE/'depressions_r1/out/DEPRESSION_COMPONENTS.json')
    rows=data['components_detail'][:4]
    address=[]
    for row in rows:
        i=index[tuple(row['native'])];r,c=row['fine_rc'];address.append((i*h+r)*w+c)
    chart_r=10512070.;lat,_,dy,dx=chart
    ns=chart_r*np.radians(dy);ew=chart_r*np.radians(dx)*np.cos(np.radians(lat-p[:,0]*h*dy))
    rr,cc=np.indices((h,w));step=fields['step_km'];peak=fields['peak_yx']*step
    near=np.linalg.norm(p*step-peak,axis=1)<13.
    for i in np.flatnonzero(near):
        yy=(p[i,0]+(rr+.5)/h-.5)*step[0];xx=(p[i,1]+(cc+.5)/w-.5)*step[1]
        valid[i]&=np.hypot(yy-peak[0],xx-peak[1])>11.
    receiver=(tid*h+tr)*w+tc
    par,cost=least_loss(raw,valid,neighbors(p),ns,ew,receiver,np.array(address,dtype=np.int64))
    proofs=[]
    for head,price,row in zip(address,cost,rows):
        here=head; ids=[head]
        while here!=receiver:
            here=int(par[here]); assert here>=0
            ids.append(here)
        k,r,c=np.unravel_index(ids,raw.shape)
        places=p[k]+np.column_stack(((r+.5)/h-.5,(c+.5)/w-.5))
        metric=places*step
        lengths=np.r_[0.,np.hypot(*(np.diff(metric,axis=0).T))]
        dist=np.cumsum(lengths)
        before=raw[k,r,c]
        cut=before.copy()
        for i in range(1,len(cut)):cut[i]=min(cut[i],cut[i-1]-.16*lengths[i])
        largest=int(np.argmax(before-cut))
        proof=dict(start_native=row['native'],head_raw_m=float(before[0]),length_km=float(dist[-1]),cost_m_equivalent=float(price),
                   largest_raw_sill_m=float(before.max()),required_max_cut_m=float((before-cut).max()),
                   closest_to_original_summit_km=float(np.linalg.norm(metric-peak,axis=1).min()),
                   largest_cut_native=p[k[largest]].tolist(),largest_cut_fine_rc=[int(r[largest]),int(c[largest])],
                   kilometres_requiring_cut_over_100m=float(lengths[before-cut>100.].sum()),
                   kilometres_requiring_cut_over_400m=float(lengths[before-cut>400.].sum()))
        proofs.append(proof)
    write(args.out/'SADDLES.json',dict(status='DIAGNOSED',source=state['identity'],minimum_peak_guard_km=11.,
          candidate_path_proofs=proofs,scope='Least adverse height-change paths on the raised native field, with a physical distance penalty. No elevations changed.'))


if __name__=='__main__':dispatch(main)
