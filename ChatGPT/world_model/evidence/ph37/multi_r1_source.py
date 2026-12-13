"""Test raised drainage on LP-1 windows that reach multiple exact ordinary faces."""

import os
from pathlib import Path
import tempfile

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from world_model.evidence.ht35.landform import eased, neighbors, rock
from world_model.evidence.ph37.carve import load_controls
from world_model.evidence.ph37.lone import LoneShape, seated_lone
from world_model.evidence.ph37.raised_drainage import RaisedValleys, physical_network
from world_model.evidence.ph37.raised_receiver import grade_from_dry_faces
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json


HERE=Path(__file__).resolve().parent


def relief_preview(path,coords,terrain,valid,h,w,ns,ew, center):
    bounds=coords.min(axis=0); extent=(coords.max(axis=0)-bounds+1)*[h,w]
    grid=np.full(extent,np.nan)
    for k,(r,c) in enumerate((coords-bounds)*[h,w]):grid[r:r+h,c:c+w]=np.where(valid[k],terrain[k],np.nan)
    r,c=(center-bounds)*[h,w]+[h//2,w//2]; border=120
    view=grid[max(0,r-border):min(extent[0],r+border),max(0,c-border):min(extent[1],c+border)]
    mask=np.isfinite(view);assert mask.any()
    q=view[tuple(nd.distance_transform_edt(~mask,return_distances=False,return_indices=True))]
    n,e=np.gradient(q); n/=ns;e/=ew
    a=(.707+.5*(e-n))/np.sqrt(1+n*n+e*e); a=np.clip(1.+1.6*(a-.707),.32,1.42)
    rgb=np.clip(a[...,None]*[163,171,142],0,255).astype('uint8');rgb[~mask]=[239,235,223]
    Image.fromarray(rgb).save(path)
    slopes=np.degrees(np.arctan(np.hypot(n,e)))
    return float(np.max(slopes[nd.binary_erosion(mask,structure=np.ones((3,3)))]))


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination']);fields,key=load_controls(store)
    box=fields['bbox'];declared.require_inside('lp',box.tolist(),root=root)
    bound=HERE/'ports_r1/out/RAISED_PORTS.json';plan=load_json(bound);assert plan['status']=='PASS'
    original=load_json(HERE/'partial_r2/out/TERRAIN.json');path=store/original['restart']
    assert file_identity(path)==plan['actual_ordinary_terrain']==original['identity']
    with np.load(path) as f:
        ordinary=f['coords'];old=f['height'];chart=f['chart'];h,w=map(int,f['subdivision'])
    inherited={tuple(q):i for i,q in enumerate(ordinary)}
    step=fields['step_km']; peak=fields['peak_yx']*step
    shape=LoneShape(tuple(peak),tuple(fields['axes_km']),float(fields['bearing_rad']),fields['peak_target_m'],fields['tier_cap_m'],133)
    ry,rx=np.indices((h,w)); oy=(ry+.5)/h-.5;ox=(rx+.5)/w-.5
    ro=fields['dry']&(fields['rough']==1)
    by,bx=np.indices(ro.shape)+box[:2,None,None]; boundary=np.array(plan['receiving_faces'][0]['existing_native_yx'])
    def sample(xy,kind):return nd.map_coordinates(fields[kind],(xy-box[:2]).T,order=1)
    def surface(xy,fraction,seat_share):
        b=sample(xy,'background')+fraction*sample(xy,'uplift_amplitude')
        world=seated_lone(shape,*(xy*step).T,b,sample(xy,'stamp_signed_depth'))
        return b+seat_share*(world-b)
    receipts=[]
    with tempfile.TemporaryDirectory(dir=args.work) as tmp:
        scratch=Path(tmp); files={}
        for yd,xd in ((8,13),(14,21)):
            selected=(np.abs(by-boundary[0])<=yd)&(np.abs(bx-boundary[1])<=xd)&ro
            group,_=nd.label(selected)
            ports=[]
            for port in plan['receiving_faces']:
                new=np.asarray(port['raised_dry_neighbor']); inherited_q=np.asarray(port['existing_native_yx'])
                region=int(group[tuple(new-box[:2])]); fr,fc=port['existing_fine_rc']
                if region and np.all(np.abs(inherited_q-boundary)<=[yd,xd]):
                    assert old[inherited[tuple(inherited_q)],fr,fc]==port['exact_height_m']
                    ports.append((inherited_q,fr,fc,port['exact_height_m'],region))
            assert len(ports)>=2
            shape_mask=np.isin(group,[row[4] for row in ports]); p=np.argwhere(shape_mask)+box[:2]
            n=len(p); coords=np.vstack((p,np.asarray([row[0] for row in ports])))
            assert len(np.unique(coords,axis=0))==len(coords)
            stages=np.r_[np.full(n,np.nan),[row[3] for row in ports]]
            curves,proof=physical_network(coords,step,lambda xy:surface(xy,.35,1.),lambda xy:surface(xy,.18,.76),stages)
            valley=RaisedValleys(curves);target=np.empty((len(coords),h,w));target[n:]=np.nan
            valid=np.ones(target.shape,bool); valid[n:]=False; fixed=np.zeros(target.shape,bool)
            anchors=(coords[n:]+np.asarray([[(r+.5)/h-.5,(c+.5)/w-.5] for _,r,c,_,_ in ports]))*step
            tree=cKDTree(anchors)
            for k,q in enumerate(p):
                xy=np.column_stack(((q[0]+oy).ravel(),(q[1]+ox).ravel())); y,x=(xy*step).T
                extent=sample(xy,'uplift_amplitude').reshape((h,w));mean=surface(xy,.35,1.).reshape((h,w))
                ceiling=np.maximum(sample(xy,'background').reshape((h,w))+.55*extent,mean)
                solid=np.minimum(ceiling,mean+.5*rock(y,x).reshape((h,w)))
                data=valley.carve(y.reshape((h,w)),x.reshape((h,w)),solid,extent)
                distance,port=tree.query(xy*step);d=distance.reshape((h,w));port=port.reshape((h,w))
                approach=stages[n:][port]+4.2*d+.56*d**1.43
                blend=1.-eased((d-.11)/1.16)
                target[k]=(1.-blend)*data+blend*approach
            for k,(_,r,c,level,_) in enumerate(ports,n):
                target[k,r,c]=level; valid[k,r,c]=True; fixed[k,r,c]=True
            lat,_,dy,dx=chart; radius=10512070.;ns=radius*np.radians(dy);ew=radius*np.radians(dx)*np.cos(np.radians(lat-coords[:,0]*h*dy))
            result,direction=grade_from_dry_faces(target,valid,fixed,neighbors(coords),ns,ew)
            only=valid&~fixed; assert np.all(direction[only]>0)
            increase=(result-target)[only]
            center=p[np.argmin(np.linalg.norm((p-(boundary+[2.,-6.]))*step,axis=1))]
            png=scratch/f'raised-boundary-{yd}.png';m=relief_preview(png,coords,result,valid,h,w,ns,np.median(ew),center)
            name=f'terrain/hill-country/19-58-and-19-59-{key}/qa/raised-boundary-{yd}.png';files[name]=(png,file_identity(png))
            receipts.append(dict(source_shape=[2*yd+1,2*xd+1],dry_samples=int(only.sum()),exact_receiving_faces=[r[3] for r in ports],
               raw_fill_p50_p90_p99_max_m=np.percentile(increase,[50,90,99,100]).tolist(),
               raised_relief_p10_p50_p90_m=np.percentile(result[only],[10,50,90]).tolist(),
               fill_over_10m=int(np.count_nonzero(increase>10.)),local_real_slope_degrees=m,shape_reference=name,network=proof))
        out=publish(store,f'lp-d111-raised-ordinary-join-fixtures-{key}',files,
                    dict(ordinary=original['identity'],raised_ports=file_identity(bound),source=key,
                         worker=file_identity(Path(__file__))),policy,scratch)
    write(args.out/'MULTI_FIXTURES.json',dict(status='PASS',fixed_existing_faces=True,raised_top=shape.peak_m,raised_cap=shape.tier_cap_m,
          r102_mean_peak_fractions=[.35,.55],windows=receipts,qa_release=out))


if __name__=='__main__':dispatch(main)
