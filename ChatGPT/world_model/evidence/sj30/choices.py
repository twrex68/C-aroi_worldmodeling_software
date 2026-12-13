"""Test water-only continuations around the first northern bank without extending the ice path."""
import heapq
from pathlib import Path
import os
import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model.safe_io import load_json,file_identity
from world_model.obligations import declared
from world_model.lp_production_store import publish
from survey import HERE,POLICY,FRAME,NATIVE,save,dispatch


def shortest(mask,start,goal):
    """Connected cardinal/diagonal route with no dry corner cutting."""
    rr,cc=mask.shape
    if not mask[start].item() or not np.any(mask&goal):
        return None
    dist=np.full(mask.shape,np.inf)
    prior=np.full(mask.shape,-1,np.int64)
    dist[start]=0.
    que=[(0.,*start)]
    while que:
        d,y,x=heapq.heappop(que)
        if d!=dist[y,x]:
            continue
        if goal[y,x]:
            trail=[(y,x)]
            while (y,x)!=start:
                y,x=divmod(prior[y,x],cc)
                trail.append((y,x))
            return np.asarray(trail[::-1]),d*250.
        for dy,dx in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)):
            yy,xx=y+dy,x+dx
            if yy<0 or xx<0 or yy==rr or xx==cc or not mask[yy,xx]:
                continue
            if dy and dx and not (mask[yy,x] and mask[y,xx]):
                continue
            cand=d+(2**.5 if dy and dx else 1.)
            if cand<dist[yy,xx]:
                dist[yy,xx]=cand
                prior[yy,xx]=y*cc+x
                heapq.heappush(que,(cand,yy,xx))
    return None


def main(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,4750,1950,8120],root=data)
    policy=load_json(POLICY);store=Path(policy['destination'])
    tf=NativeTransform.from_json(data/FRAME)
    with np.load(data/NATIVE) as g:
        cls=g['cls']; lakes=g['lake_id']
    meta=load_json(store/'restart/fjords/r13-1/revised-grid.json')
    inv=np.linalg.inv(meta['native_to_along_across_m'])
    face=np.asarray(meta['face_native_yx'])
    with np.load(store/meta['products']['shelf']) as src:
        axis=np.column_stack(np.where(src['axis']))
        st,ct=src['along_m'],src['across_m']
    tail=axis[st[axis[:,1]]>=st[-1]-4000]
    secs=np.unique(tail[:,1])
    ctl=np.array([[st[j],np.median(ct[tail[tail[:,1]==j,0]])] for j in secs])
    slope=np.polyfit(ctl[:,0]-ctl[-1,0],ctl[:,1]-ctl[-1,1],1)[0]
    tangent=np.array([1.,slope])/np.hypot(1.,slope)
    lateral=np.array([-tangent[1],tangent[0]])
    station=np.arange(-6000.,55001,250.); width=np.arange(-50000.,50001.,250.)
    along,across=np.meshgrid(station,width)
    xy=ctl[-1]+along[:,:,None]*tangent+across[:,:,None]*lateral
    native=xy@inv+face
    iy,ix=np.floor(native+.5).astype(int).transpose(2,0,1)
    assert (iy>=0).all() and (iy<cls.shape[0]).all() and (ix>=0).all() and (ix<cls.shape[1]).all()
    wet=(cls[iy,ix]<=1)&(lakes[iy,ix]==0)
    for body in (1,2):
        d=load_json(store/f'restart/fjords/r13-{body}/revised-grid.json')
        with np.load(store/d['products']['native']) as patch:
            y0,x0=patch['origin_yx'];w=patch['wet']
            use=(iy>=y0)&(iy<y0+w.shape[0])&(ix>=x0)&(ix<x0+w.shape[1])
            wet[use]=w[iy[use]-y0,ix[use]-x0]
    mid=np.where(width==0)[0].item();zero=np.where(station==0)[0].item()
    end=np.where(station==22500)[0].item()
    straight=wet[mid,zero:end+1]
    hit=int(np.where(~straight)[0][0]+zero)
    xs=np.flatnonzero(wet[mid,hit:end+1])
    clears=int(hit+xs[0]) if len(xs) else end
    gate=(hit+clears)//2
    landlabels,_=ndimage.label(~wet)
    barrier=landlabels==landlabels[mid,hit]
    touches_chart=np.any(barrier[0]) or np.any(barrier[-1]) or np.any(barrier[:,0]) or np.any(barrier[:,-1])
    sr=ndimage.distance_transform_edt(np.pad(wet,1,constant_values=False))[1:-1,1:-1]*250.
    # Report lower nominal shore clearances after subtracting half a 250 m cell diagonal.
    clearance=np.maximum(0.,sr-np.sqrt(2.)*125.)
    destinations=wet & (along==station[end]) & (abs(across)<=15000.)
    start=(mid,zero)
    results=[]
    for side in (-1,1):
        mask=wet & (along>=-2000.) & (along<=station[end]) & (abs(across)<=40000.)
        mask[:,gate]&=side*width>0
        # Keep both sides' endpoint search in the same forward 22.5 km region.
        candidates=[]
        for radius in (0.,500.,1000.,2000.,3000.,4000.,5000.,5650.):
            # The existing sill/inner-trough end inherits the actual local
            # cross-section there. Test the stated clearance after the first 3 km.
            eligible=mask & ((along<3000.)|(clearance>=radius))
            route=shortest(eligible,start,destinations)
            if route is None:
                continue
            cells,length=route
            yy,xx=cells.T
            assert (wet[yy,xx]).all()
            cross=np.where(xx==gate)[0][0]
            lat,lon=tf.latlon(*native[yy[cross],xx[cross]])
            halfs=clearance[yy[along[yy,xx]>=3000.],xx[along[yy,xx]>=3000.]]
            trim=cells[::max(1,len(cells)//12)].tolist()
            candidates.append(dict(checked_clearance_radius_m=radius,length_km=float(length/1000),
                 geographic_crossing_latlon=[float(lat),float(lon)],minimum_after_3km_m=float(halfs.min()),
                 at_gate_across_and_along_km=[float(width[yy[cross]]/1000),float(station[gate]/1000)],
                 signed_offset_range_km=[float(width[yy].min()/1000),float(width[yy].max()/1000)],
                 route_sample_native_yx=[native[a,b].tolist() for a,b in trim]))
        results.append(dict(side=side,water_route_exists=bool(candidates),passes_at_checked_clearances=candidates))
    assert any(x['water_route_exists'] for x in results)
    loc=lambda r,c:list(map(float,tf.latlon(*native[r,c])))
    summary=dict(status='PASS',northern_trough_end=loc(mid,zero),first_dry_km=float(station[hit]/1000),
            next_wet_on_bearing_km=float(station[clears]/1000) if wet[mid,clears] else None,
            first_dry_coordinate=loc(mid,hit),barrier_reaches_probe_chart_edge=bool(touches_chart),
            barrier_grid_cells=int(barrier.sum()),geographic_gate_km=float(station[gate]/1000),
            candidate_destination_distance_km=float(station[end]/1000),solutions=results,
            constraints='Original 250 m plane, corrected native marine footprint ~0.5–2.25 km source spacing, source-heading frame. All compared routes stay on mapped water. A shortest route on native water is not an ice route or a new terrain control. Physical navigable width cannot be inferred from these bounds.',
            registry_sha256=declared.record()['registry_sha256'],producer=file_identity(Path(__file__)))
    dest='restart/fjords/r13-outer-water-options-v1.json'
    p=args.work/'options.json';save(p,summary)
    rec=publish(store,'r13-outer-water-options-v1',{dest:(p,file_identity(p))},
        dict(index=dest,height_free=True,carved_new_outer_valley=False,first_dry_km=summary['first_dry_km'],
             new_ice_path_assigned=False),policy,args.work)
    save(args.out/'OPTIONS.json',dict(**summary,release=rec))


if __name__=='__main__':
    dispatch(main)
