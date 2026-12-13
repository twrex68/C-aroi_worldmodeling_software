"""Grade low valley floors and round tight bends on the signed hill-country terrain."""
import os
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage

from world_model.evidence.wa33.common import POLICY,dispatch,prior,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
HM=HERE.parent/'hm33'
sys.path.insert(0,str(HM))
from hills import drainage,walk,MOVES
from numba import njit
from realism import gradnoise,raw_grade

BATCH='lp-d111-hill-country-35-65-and-coast-v3'
PREFIX='hill-country/35-65-v3'
PACK=f'restart/{PREFIX}/terrain-and-drainage.npz'
HALO=88


@njit
def outgoing_dependencies(old,codes,marine,ruled,neighbors):
    # A protected neighbouring catchment may already drain through the ruled hill patch.
    # Protect its actual descending path as well as its original source cells.
    n,h,w=old.shape
    guard=np.zeros(old.shape,np.bool_)
    for k in range(n):
        if not ruled[k]:guard[k,:,:]=True
    order=np.argsort(old.ravel())
    for ix in range(len(order)-1,-1,-1):
        v=order[ix];k,y,x=v//(h*w),(v//w)%h,v%w
        if not guard[k,y,x] or marine[k]:continue
        a,b=MOVES[codes[k,y,x]-1]
        j,r,c=walk(k,y,x,a,b,neighbors,h,w)
        if j<0 or old[k,y,x]<=old[j,r,c]:raise ValueError('Broken original hill drainage dependency')
        guard[j,r,c]=True
    return guard


def smooth(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)


def valley_relief(height,owned,ry,rx,ns,ew):
    """Deform free valley floors gradually, with zero adjustment near all ownership boundaries."""
    valid=np.isfinite(height)
    if not owned.any() or not valid.any():
        return height
    points=ndimage.distance_transform_edt(~valid,return_distances=False,return_indices=True)
    h=height[tuple(points)]
    core=ndimage.gaussian_filter(h,7.,mode='nearest')
    regional=ndimage.gaussian_filter(h,21.,mode='nearest')
    # Locate concave valley networks and spread the adjustment gently across their lower walls.
    valley=smooth((regional-h+.5)/7.)
    influence=ndimage.gaussian_filter(valley,5.0)
    setback=ndimage.distance_transform_edt(owned)
    share=smooth((setback-10.)/22.)*influence
    yy,xx=np.indices(h.shape,dtype=np.float64)
    y=(yy+ry)*ns*.001
    x=(xx+rx)*ew*.001
    # The varying rock orientation moves the broad bend and its tributaries together.
    wy=(.95*gradnoise(y,x,6.7,.63,381)+.32*gradnoise(y,x,2.9,-.72,763))*1000./ns
    wx=(1.25*gradnoise(y,x,8.3,-.91,661)+.35*gradnoise(y,x,3.4,.35,451))*1000./ew
    offset=np.stack((yy+share*wy,xx+share*wx))
    moved=ndimage.map_coordinates(h,offset,order=1,mode='nearest',prefilter=False)
    round_floor=ndimage.map_coordinates(core,offset,order=1,mode='nearest',prefilter=False)
    # Far hills keep their short relief. A concave floor trades a sharp lip for curved banks.
    delta=share*(.29*(moved-h)+.71*(round_floor-h))
    result=height.copy()
    result[owned]=height[owned]+10.*np.tanh(delta[owned]/10.)
    return result


def main(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path(load_json(POLICY)['destination'])
    packet=prior(store,BATCH,PACK)
    with np.load(packet,allow_pickle=False) as f:
        old=f['height_m']
        fields={k:f[k] for k in f if k not in ('height_m','receiver_code')}
        codes=f['receiver_code']
    coords=fields['coords'];marine=fields['marine'];ruled=fields['ruled']
    lo=coords.min(axis=0);hi=coords.max(axis=0)+1
    declared.require_inside('lp',[*map(int,lo),*map(int,hi)],root=data)
    ns=float(np.deg2rad(fields['dlat_deg'])*10512070.)
    ew=10512070.*np.deg2rad(fields['dlon_deg'])*np.cos(np.deg2rad(fields['latitude_at_y0']-coords[:,0]*fields['subdivision'][0]*fields['dlat_deg']))
    pitch=float(ew.mean())
    sy,sx=map(int,fields['subdivision'])
    index={tuple(v):k for k,v in enumerate(coords)}
    neighbors=np.array([[[index.get(tuple(p+[y,x]),-1) for x in [-1,0,1]] for y in [-1,0,1]] for p in coords],np.int32)
    guard=outgoing_dependencies(old,codes,marine,ruled,neighbors)
    target=old.copy()
    for group in np.unique(coords[ruled]//18,axis=0):
        ids=np.flatnonzero(((coords//18)==group).all(axis=1)&ruled)
        a,b=coords[ids].min(axis=0)*[sy,sx]-HALO
        c,d=(coords[ids].max(axis=0)+1)*[sy,sx]+HALO
        dense=np.full((c-a,d-b),np.nan)
        owned=np.zeros(dense.shape,bool)
        for y in range(a//sy,(c-1)//sy+1):
            for x in range(b//sx,(d-1)//sx+1):
                k=index.get((y,x))
                if k is None:continue
                t=y*sy-a;l=x*sx-b
                ymin,xmin=max(0,t),max(0,l)
                ymax,xmax=min(t+sy,c-a),min(l+sx,d-b)
                sl=np.s_[ymin:ymax,xmin:xmax]
                dense[sl]=old[k,ymin-t:ymax-t,xmin-l:xmax-l]
                owned[sl]=~guard[k,ymin-t:ymax-t,xmin-l:xmax-l]
        fixed=valley_relief(dense,owned,a,b,ns,pitch)
        for k in ids:
            y,x=coords[k]*[sy,sx]-[a,b]
            target[k]=fixed[y:y+sy,x:x+sx]
    before=target-old
    assert np.array_equal(target[~ruled],old[~ruled]) and np.max(np.abs(before))<=10.001
    # Use the source field's sea exits and give every low point a descending neighbour.
    # The lower bound is conservative inside the signed +/-100 m regional envelope.
    final=raw_grade(target,np.maximum(0.,old-10.),marine,neighbors,ns,ew)
    np.testing.assert_allclose(final[guard],old[guard],atol=5.e-10,rtol=0.)
    final[guard]=old[guard]
    direction,runoff,_=drainage(final,marine,neighbors,ns,ew,True)
    assert np.all(direction[~marine]>0) and np.all(final[marine]==0.)
    assert np.array_equal(codes[~ruled],direction[~ruled])
    diff=final-old
    assert np.max(np.abs(diff))<=10.001
    assert np.isclose(runoff[marine].sum(),sum(ew[~marine])*ns*sy*sx,rtol=1e-10)
    output=args.out/'HILLS.npz'
    np.savez_compressed(output,**fields,height_m=final,receiver_code=direction)
    state=load_json(HM/'carve_r5/out/HILLS.json')
    state.update(valley_refinement=dict(source=BATCH,source_hash=file_identity(packet),protected_unchanged=int(old[~ruled].size),
             connected_fixed_routes_on_signed_land=int(guard[ruled].sum()),
             changed=int(np.count_nonzero(diff)),max_abs_m=float(np.abs(diff).max()),
             p50_p90_p99_abs_m=np.percentile(np.abs(diff[ruled]),[50,90,99]).tolist(),
             filled_one_m=int(np.sum((final-target)[ruled]>1.)),code=file_identity(Path(__file__))),
             packed=file_identity(output),construction=file_identity(Path(__file__)))
    write(args.out/'HILLS.json',state)


if __name__=='__main__':
    dispatch(main)
