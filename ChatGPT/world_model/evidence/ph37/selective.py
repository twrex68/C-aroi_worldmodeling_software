"""Open measured closed basins on selected curved channels at their existing raised bed levels."""

import hashlib
import os
from pathlib import Path
import tempfile

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from world_model.evidence.ht35.landform import eased, neighbors, rock
from world_model.evidence.ph37.carve import load_controls
from world_model.evidence.ph37.guidecuts import inherited_paths
from world_model.evidence.ph37.repair import grade_target
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE=Path(__file__).resolve().parent
RADIUS=10512070.


def carried_profile(start,end,prior_start,bed,route,heads,anchor):
    """Keep measured thalweg heights where they already fall; limit only the downstream sills."""
    points,inverse=np.unique(np.round(np.concatenate((start,end)),9),axis=0,return_inverse=True)
    count=len(start); src,dst=inverse[:count],inverse[count:]
    elevation=prior_start(points)
    prior_finite=np.isfinite(elevation)
    # Raw geometric support can be absent in tiny shoreline cut-outs. The fixed chart
    # floor is the support at that point; the incision is only evaluated on dry raster cells.
    at=np.where(prior_finite,elevation,np.inf)
    np.minimum.at(at,src,np.where(prior_finite[src],np.inf,bed))
    np.minimum.at(at,dst,np.where(prior_finite[dst],np.inf,bed))
    for index,height in heads:
        at[src[index]]=min(at[src[index]],height)
    for i in np.argsort(bed)[::-1]:
        if route[i]:
            step=np.linalg.norm(start[i]-end[i]); j,k=src[i],dst[i]
            at[k]=min(at[k],max(anchor+.008,at[j]-.16*step))
    return at[src],at[dst],int(np.count_nonzero(route & (~prior_finite[src]|~prior_finite[dst])))


def synthetic_profiles():
    proofs=[]
    for n in (81,151):
        y=.049915*np.arange(n); x=.31*np.sin(y*1.3)+.14*np.sin(y*3.3)
        line=np.column_stack((y,x));start=line[1:];end=line[:-1]
        natural=331.+5.5*y
        bump=286.*np.exp(-((y-y[n//2])/.45)**2)
        before=natural+bump
        def sample(coords):return np.interp(coords[:,0],y,before)
        original=112.+1.2*y[1:]; active=np.ones(n-1,bool)
        z0,z1,missing=carried_profile(start,end,sample,original,active,[(n-2,before[-1])],112.)
        after=np.r_[z1[0],z0]
        assert missing==0 and np.all(z0>z1) and after[0]==before[0] and after[-1]==before[-1]
        assert np.max(before-after)>200. and np.min(after)>300.
        proofs.append(dict(arcs=n-1,exact_start_end=True,minimum_before_m=float(before.min()),
            minimum_after_m=float(after.min()),maximum_cut_m=float((before-after).max()),all_curve_segments_descend=True))
    return proofs


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    tests=synthetic_profiles();write(args.out/'PROFILE_FIXTURES.json',dict(status='PASS',fixtures=tests))
    policy=load_json(POLICY);store=Path(policy['destination']);fields,key=load_controls(store)
    baseline=load_json(HERE/'route_r1/out/TERRAIN.json');assert baseline['source_key']==key
    graded=store/baseline['restart'];assert file_identity(graded)==baseline['identity']
    with np.load(graded) as f:
        p=f['coords']; prior=f['height'];signed=f['signed'];stamp=f['stamp'];box=f['bbox'];chart=f['chart']
        tid=int(f['terminal_index']);tr,tc=map(int,f['terminal_rc']);h,w=map(int,f['subdivision'])
    declared.require_inside('lp',box.tolist(),root=root)
    raw=np.empty_like(prior)
    for stage in HERE.glob('carve_r*/out/CARVED.json'):
        part=load_json(stage)
        if part['source_key']!=key:continue
        source=store/part['restart'];assert file_identity(source)==part['identity']
        with np.load(source) as f:raw[f['indices']]=f['height']
    valid=np.isfinite(prior);wet=np.zeros_like(valid);wet[tid,tr,tc]=True
    step=fields['step_km'];ry,rx=np.indices((h,w)); oy=(ry+.5)/h-.5;ox=(rx+.5)/w-.5
    origin=float(raw[tid,tr,tc]);lat,_,dy,dx=chart
    ns=RADIUS*np.radians(dy);ew=RADIUS*np.radians(dx)*np.cos(np.radians(lat-p[:,0]*h*dy))
    at=p-box[:2]; far_floor=fields['background'][tuple(at.T)]-94.
    idmap=np.full(fields['dry'].shape,-1,int);idmap[tuple(at.T)]=np.arange(len(p))
    def sample(pos):
        xy=pos/step+.5; base=np.floor(xy).astype(int); sub=np.clip(np.floor((xy-base)*[h,w]).astype(int),0,[h-1,w-1])
        base-=box[:2]
        inside=((base>=0)&(base<idmap.shape)).all(axis=1); base=np.clip(base,0,np.asarray(idmap.shape)-1)
        ids=idmap[tuple(base.T)]; answer=raw[np.maximum(0,ids),sub[:,0],sub[:,1]].copy()
        answer[(ids<0)|~inside]=np.nan
        return answer
    source=store/baseline['curved_control']
    with np.load(source) as f:
        a=f['start_yx_km'];b=f['end_yx_km'];bed=f['start_bed_m'];values=f['start_area_age_development_width_depth']
    diag_path=HERE/'depressions_r1/out/DEPRESSION_COMPONENTS.json';diag=load_json(diag_path)
    admissible=[d for d in diag['components_detail'] if d['samples']>=1000 and d['nearest_suitable_curve_km']<=.22]
    heads=[(r['curve_segment'],r['raw_floor_m']+1.75) for r in admissible]
    seed=np.zeros(len(a),bool);seed[[r[0] for r in heads]]=True
    selected=inherited_paths(a,b,bed,seed)
    z0,z1,missing=carried_profile(a,b,sample,bed,selected,heads,origin)
    assert np.all(z0[selected]>=z1[selected])
    vectors=(b-a)[selected]; ar=a[selected]; br=b[selected]; zb=z0[selected];delta=z1[selected]-zb
    width=np.clip(.038+.27*values[selected,3],.05,.31)
    mesh=cKDTree((ar+br)*.5)
    distance,_=mesh.query(p*step); rough=fields['rough'][tuple(at.T)]==1
    cut=raw.copy(); crest=fields['peak_yx']*step
    for k in np.flatnonzero(rough&(signed==0)&(distance<4.5+.55*np.linalg.norm(step))):
        y=(p[k,0]+oy)*step[0];x=(p[k,1]+ox)*step[1]
        pos=np.column_stack((y.ravel(),x.ravel())); close,near=mesh.query(pos,k=14)
        v=vectors[near]; error=pos[:,None,:]-ar[near]
        t=np.clip(np.sum(error*v,axis=2)/np.sum(v*v,axis=2),0.,1.)
        total=np.linalg.norm(error-v*t[:,:,None],axis=2)
        d=np.maximum(0.,total-width[near])
        gorge=zb[near]+t*delta[near]+270.*d**1.27+86.*d**1.92
        cap=gorge.min(axis=1).reshape((h,w))
        cap+=.23*rock(y,x)*eased(close[:,0].reshape((h,w))/.8)
        low=max(origin+.01,far_floor[k]); shift=np.maximum(0.,raw[k]-np.maximum(low,cap))
        crest_support=eased((np.hypot(y-crest[0],x-crest[1])-11.)/11.)
        cut[k]=raw[k]-shift*crest_support
    np.testing.assert_array_equal(cut[signed!=0],raw[signed!=0])
    final,code=grade_target(cut,valid,wet,neighbors(p),ns,ew,origin)
    dry=valid&~wet
    assert np.all(code[dry]>0) and not code[~dry].any() and final[tid,tr,tc]==origin
    assert np.nanmax(final)==fields['peak_target_m'] and np.count_nonzero(final==fields['peak_target_m'])==1
    residual=[]
    for k in np.flatnonzero(signed):
        xy=[at[k,0]+oy,at[k,1]+ox]
        residual.append((final[k]-nd.map_coordinates(fields['background'],xy,order=1)).ravel())
    residual=np.concatenate(residual); assert residual.min()>=-100.001 and residual.max()<=100.001
    ring=abs(fields['stamp_signed_depth'][tuple(at.T)])<=4.
    fill=final-cut;diff=raw-cut
    report=dict(dry=int(dry.sum()),peak_m=float(np.nanmax(final)),minmax_signed_relative_m=[float(residual.min()),float(residual.max())],
                prior_r1_samples_filled_over_10m=baseline['fill_over_10m'],remaining_fill_over_10m=int(np.count_nonzero(fill>10.)),
                remaining_ring_maximum_fill_m=float(fill[ring].max()),maximum_cut_m=float(np.nanmax(diff)),
                cut_over_100m=int(np.count_nonzero(diff>100.)),targeted_basins=len(heads),active_segments=int(selected.sum()),
                segment_edges_without_two_local_raw_samples=missing,crest_exact_uncut_radius_km=11.,closure_components=file_identity(diag_path))
    write(args.out/'SELECTIVE_CHECK.json',report)
    newkey=hashlib.sha256((key+file_identity(HERE/'selective.py')['sha256']+report['closure_components']['sha256']).encode()).hexdigest()[:12]
    name=f'restart/hill-country/19-58-and-19-59-{newkey}/terrain-and-drainage.npz'
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder);output=tmp/'terrain.npz'
        np.savez_compressed(output,coords=p,height=final,codes=code,signed=signed,stamp=stamp,bbox=box,terminal_index=tid,
                            terminal_rc=[tr,tc],chart=chart,subdivision=[h,w])
        ident=file_identity(output)
        receipt=publish(store,f'lp-d111-paired-hills-{newkey}-drainage',{name:(output,ident)},report,policy,tmp)
    write(args.out/'TERRAIN.json',dict(status='PASS',release=receipt,source_key=newkey,restart=name,identity=ident,
          curved_control=baseline['curved_control'],max_pitch_m=baseline['max_pitch_m'],**report))


if __name__=='__main__':dispatch(main)
