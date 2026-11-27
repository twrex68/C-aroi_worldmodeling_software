"""Read red 795 against the physically registered 50 m shore in the revised northern-mouth window."""
import argparse
from pathlib import Path
import os
import traceback

import numpy as np
from scipy import ndimage
from world_model.obligations import declared
from plan import HERE,load_json,save,POLICY,file_identity

def test():
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[299,6325,369,6407],root=data)
    store=Path(load_json(POLICY)['destination'])
    r=next(r for r in load_json(HERE/'plan_r2/out/ROOTS.json')['roots'] if r['id']=='LP_trunk_795')
    meta=load_json(store/'restart/fjords/r13-1/revised-grid.json');path=store/'water/fjords/r13-1/revised-mouth-50m.npz'
    receipt=load_json(store/'releases/r13-revised-shore-and-trough-1.json')
    assert file_identity(path)==receipt['files']['water/fjords/r13-1/revised-mouth-50m.npz']
    with np.load(path) as z:wet=z['wet'];along=z['along_m'];across=z['across_m'];bed=z['bed_m']
    col=int(np.searchsorted(along,0));rr=int(np.searchsorted(across,0));seed=np.zeros(wet.shape,bool);seed[rr,col]=True
    ocean=ndimage.binary_propagation(seed,mask=wet)
    origin=meta['face_native_yx'];matrix=np.array(meta['native_to_along_across_m'])
    pts=np.array(r['polyline'])
    def loc(p):
        xy=(p-origin)@matrix
        return (xy[...,::-1]-[across[0],along[0]])/50.
    xy=loc(pts);mouth=xy[0];iy,ix=np.where(ocean)
    d=np.hypot(iy-mouth[0],ix-mouth[1])
    k=int(d.argmin())
    best=np.array([iy[k],ix[k]])
    native=(best[::-1]*50+[along[0],across[0]])@np.linalg.inv(matrix)+origin
    ref=(int(round(mouth[0])),int(round(mouth[1])))
    sampled=np.concatenate([np.linspace(a,b,int(np.linalg.norm(b-a)*4)+2) for a,b in zip(xy[:-1],xy[1:])]);pos=np.rint(sampled).astype(int)
    inside=(pos>=0).all(1)&(pos<ocean.shape).all(1)
    seen=np.zeros(len(pos),bool);seen[inside]=ocean[tuple(pos[inside].T)]
    return dict(face=origin,first_source_native_yx=pts[0].tolist(),source_fine_rc=mouth.tolist(),wet_at_source=bool(wet[ref]),connected_to_sill_at_source=bool(ocean[ref]),closest_connected_wet_native_yx=native.tolist(),
        closest_connected_wet_m=float(d[k]*50),closest_wet_bed_m=float(bed[tuple(best)]) if np.isfinite(bed[tuple(best)]) else None,
        source_centerline_wet_samples=int(seen.sum()),source_centerline_in_revision=int(inside.sum()),source_centerline_wet_intercept_rc=sampled[np.flatnonzero(seen)[0]].tolist() if seen.any() else None)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:save(a.out/'NORTHERN.json',test())
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
