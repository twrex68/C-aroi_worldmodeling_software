"""Qualify drainage-first valley shaping on two raised LP-1 boundary windows."""

import os
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

from world_model.evidence.ht35.landform import eased, neighbors, rock
from world_model.evidence.ph37.carve import load_controls
from world_model.evidence.ph37.lone import LoneShape, seated_lone
from world_model.evidence.ph37.raised_drainage import RaisedValleys, physical_network
from world_model.evidence.ph37.repair import grade_target
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json


HERE=Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination']); fields,_=load_controls(store)
    box=fields['bbox'];declared.require_inside('lp',box.tolist(),root=root)
    env=load_json(HERE/'partial_r1/out/TERRAIN.json');base=store/env['restart'];assert file_identity(base)==env['identity']
    with np.load(base) as f:
        p0=f['coords'];z0=f['height'];h,w=map(int,f['subdivision']); chart=f['chart']; terminal=int(f['terminal_index'])
    step=fields['step_km'];ro=(fields['rough']==1)&fields['dry'];local0=tuple((p0-box[:2]).T)
    stage=z0[:,h//2,w//2]; nearby=nd.binary_dilation(ro)[local0] & np.isfinite(stage)
    nearby[terminal]=False
    targets=np.flatnonzero(nearby); issue=np.array([1898,5625]); opt=[]
    for i in targets:
        q=p0[i]-box[:2]
        distance=float(np.linalg.norm((p0[i]-issue)*step))
        for a,b in ((-1,0),(1,0),(0,-1),(0,1)):
            if not ro[tuple(q+[a,b])]:continue
            y=slice(2,-2) if not a else 0 if a<0 else h-1
            x=slice(2,-2) if not b else 0 if b<0 else w-1
            face=z0[i,y,x]
            j=int(np.argmin(face))+2
            opt.append((float(face.min()),distance,i,j if not a else y,j if not b else x))
    assert opt
    nearest_low=min(entry[1] for entry in opt if entry[0]<=320.)
    level,_,index,fr,fc=min(entry for entry in opt if entry[1]<=nearest_low+12.)
    boundary=p0[index];loc0=boundary-box[:2]; assert np.isfinite(level)
    yr,xr=np.indices(ro.shape)+box[:2,None,None]
    amplitude=fields['uplift_amplitude'];bg=fields['background'];signed=fields['signed']
    ry,rx=np.indices((h,w)); dy=(ry+.5)/h-.5;dx=(rx+.5)/w-.5
    peak=fields['peak_yx']*step
    shape=LoneShape(tuple(peak),tuple(fields['axes_km']),float(fields['bearing_rad']),fields['peak_target_m'],fields['tier_cap_m'],133)
    def field(xy,ground):return nd.map_coordinates(ground,(xy-box[:2]).T,order=1)
    def relief(xy,fraction):
        y,x=(xy*step).T
        mean=field(xy,bg)+fraction*field(xy,amplitude)
        dist=field(xy,fields['stamp_signed_depth'])
        seated=seated_lone(shape,y,x,mean,dist)
        return mean+(.76 if fraction<.3 else 1.)*(seated-mean)
    results=[]
    for yd,xd in ((7,11),(11,17)):
        frame=(np.abs(yr-boundary[0])<=yd)&(np.abs(xr-boundary[1])<=xd)&fields['dry']
        labels,_=nd.label(frame); sel=labels[tuple(loc0)];assert sel
        coords=np.argwhere(labels==sel)+box[:2]
        local=tuple((coords-box[:2]).T); ratio=ro[local]
        assert ratio.any() and not ratio.all()
        stop=int(np.flatnonzero((coords==boundary).all(axis=1)).item())
        outlets=np.full(len(coords),np.nan);outlets[stop]=level
        curves,proof=physical_network(coords,step,lambda q:relief(q,.35),lambda q:relief(q,.18),outlets)
        geom=RaisedValleys(curves);z=np.empty((len(coords),h,w));source_ref=[]
        for k,(ry,cx) in enumerate(coords):
            xy=np.column_stack(((ry+dy).ravel(),(cx+dx).ravel())); y,x=(xy*step).T
            ground=relief(xy,.35).reshape((h,w));amp=field(xy,amplitude).reshape((h,w))
            bent=rock(y,x).reshape((h,w)); zcap=field(xy,bg).reshape((h,w))+.55*amp
            candidate=ground+.51*bent
            ordinary=amp<1.;candidate[~ordinary]=np.minimum(candidate[~ordinary],np.maximum(zcap[~ordinary],ground[~ordinary]))
            z[k]=geom.carve(y.reshape((h,w)),x.reshape((h,w)),candidate,amp)
            if signed[local][k]:z[k]=np.clip(z[k],field(xy,bg).reshape((h,w))-99.,field(xy,bg).reshape((h,w))+99.)
            if ratio[k]:source_ref.append(ground.ravel())
        valid=np.ones(z.shape,bool);valid[stop]=False;valid[stop,fr,fc]=True
        wet=np.zeros_like(valid);wet[stop,fr,fc]=True;z[wet]=level
        radius=10512070.;lat,_,sy,sx=chart
        ns=radius*np.radians(sy);ew=radius*np.radians(sx)*np.cos(np.radians(lat-coords[:,0]*h*sy))
        fitted,codes=grade_target(z,valid,wet,neighbors(coords),ns,ew,level)
        land=valid&~wet;more=fitted-z
        assert np.all(codes[land]>0) and fitted[wet].item()==level
        results.append(dict(source_shape=[2*yd+1,2*xd+1],native_land=int(len(coords)-1),native_raised=int(ratio.sum()),
                            dry_samples=int(land.sum()),fixed_dry_receiver_m=level,receiver_native=boundary.tolist(),
                            exact_lowest_drop=float((fitted[land]-level).min()),
                            raw_fill_p50_p90_p99_max_m=np.percentile(more[land],[50,90,99,100]).tolist(),
                            raised_ground_p10_p50_p90_m=np.percentile(fitted[ratio],[10,50,90]).tolist(),
                            raised_source_p10_p50_p90_m=np.percentile(np.concatenate(source_ref),[10,50,90]).tolist(),
                            curve_geometry=proof))
    write(args.out/'RAISED_FIXTURES.json',dict(status='PASS',scope='Bounded natural class tests with a fixed dry outlet sample',
           model_peak_and_tier=[shape.peak_m,shape.tier_cap_m],r102_mean_peak_fractions=[.35,.55],windows=results))


if __name__=='__main__':dispatch(main)
