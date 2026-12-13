"""Locate the filled mountain closures and follow their actual downstream saddles."""

import os
from pathlib import Path

from numba import njit
import numpy as np
from scipy import ndimage as nd

from world_model.evidence.ph37.carve import load_controls
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE=Path(__file__).resolve().parent
MOVES=np.array([[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[-1,1],[1,-1],[1,1]])


@njit
def profile(code,raw,z,where,coords,lo,selected):
    h,w=z.shape[1:]; index,r,c=selected; marks=[]
    for length in range(1000000):
        step=code[index,r,c]
        if length<15 or length%25==0 or step==0:
            marks.append((float(length),float(coords[index,0]),float(coords[index,1]),float(r),float(c),raw[index,r,c],z[index,r,c]))
        if not step:
            return marks
        a,b=MOVES[step-1]; y,r=divmod(r+a,h); x,c=divmod(c+b,w)
        index=where[coords[index,0]-lo[0]+y,coords[index,1]-lo[1]+x]
    raise ValueError('Closure profile did not reach the terminal')


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination']); field,key=load_controls(store)
    box=field['bbox'];declared.require_inside('lp',box.tolist(),root=root)
    report=load_json(HERE/'route_r1/out/TERRAIN.json');assert report['source_key']==key
    path=store/report['restart'];assert file_identity(path)==report['identity']
    with np.load(path) as f:
        p=f['coords']; z=f['height']; code=f['codes']; tid=int(f['terminal_index']); h,w=z.shape[1:]
    raw=np.empty_like(z)
    for result in HERE.glob('carve_r*/out/CARVED.json'):
        t=load_json(result)
        if t['source_key']!=key:continue
        source=store/t['restart'];assert file_identity(source)==t['identity']
        with np.load(source) as f:raw[f['indices']]=f['height']
    lift=z-raw; loc=tuple((p-box[:2]).T)
    signed=field['signed'][loc]>0; rough=field['rough'][loc]==1
    inner=field['stamp_signed_depth'][loc]>4.; ring=np.abs(field['stamp_signed_depth'][loc])<=4.
    prior_closed=np.max(np.nan_to_num(lift),axis=(1,2))
    cohorts=[('signed hills',signed),('mapped stamp core',inner),('outer stamp ring',ring),('outer LP-1',rough&~inner&~ring),
             ('ordinary approaches',~signed&~inner&~ring&~rough&(np.arange(len(p))!=tid))]
    sets=[]
    for name,mask in cohorts:
        m=lift[mask]
        sets.append(dict(cohort=name,native=int(mask.sum()),over_1_10_100_400_m=[int((m>v).sum()) for v in (1.,10.,100.,400.)],
                         increase_p50_p90_p99_max_m=np.percentile(m,[50,90,99,100]).tolist()))
    major=np.zeros(field['dry'].shape,bool); major[loc]=prior_closed>100.
    lab,size=nd.label(major,structure=np.ones((3,3)))
    lo=p.min(axis=0)-1; hi=p.max(axis=0)+2
    where=np.full(hi-lo,-1,np.int32); where[tuple((p-lo).T)]=np.arange(len(p),dtype=np.int32)
    cases=[]
    for i in range(1,size+1):
        ids=np.flatnonzero(lab[loc]==i)
        k=ids[prior_closed[ids].argmax()]
        r,c=np.unravel_index(np.nanargmax(lift[k]),(h,w))
        data=np.asarray(profile(code,raw,z,where,p,lo,(k,r,c)))
        upstream0=data[0]; best=data[np.argmax(data[:,5])]
        cases.append(dict(native_cells=len(ids),start_yx=p[k].tolist(),start_fine_rc=[int(r),int(c)],
                          max_fill_m=float(lift[k,r,c]),source_and_filled_m=upstream0[-2:].tolist(),
                          highest_unconditioned_point_on_trace=best.tolist(),trace_endpoint=data[-1].tolist(),
                          rough_at_deepest=int(field['rough'][p[k,0]-box[0],p[k,1]-box[1]]),
                          deepest_source_distance_to_stamp_km=float(field['stamp_signed_depth'][loc][k]),
                          trace_first_native=[] if len(data)==0 else data[:15].tolist()))
    cases.sort(key=lambda r:-r['max_fill_m'])
    write(args.out/'CLOSURE.json',dict(status='DIAGNOSED',cohorts=sets,case_count=len(cases),largest=cases[:12],
          trace_columns=['fine steps','native_y','native_x','fine_row','fine_col','raw_m','filled_m']))


if __name__=='__main__':dispatch(main)
