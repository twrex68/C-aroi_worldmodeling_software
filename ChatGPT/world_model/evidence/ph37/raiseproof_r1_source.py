"""Check the R151 transfer against fresh carving on two actual native geographic windows."""

import os
from pathlib import Path

import numpy as np

from world_model.evidence.ht35.landform import fine_fields
from world_model.evidence.ph37.carve import erode_shape, load_controls, transfer_raised_bed
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import load_json


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination']); fields,key=load_controls(store)
    box=fields['bbox'];declared.require_inside('lp',box.tolist(),root=root)
    dry=fields['dry'];terminal=fields['terminal'];step=fields['step_km'];bg=fields['background']
    rows=np.argwhere(dry|terminal);p=rows+box[:2]; loc=tuple(rows.T)
    end=terminal[loc]; h,w=map(int,fields['subdivision'])
    center=fields['peak_yx']
    rim=np.flatnonzero((np.abs(fields['stamp_signed_depth'][loc])<2.6)&~end)
    middle=p[rim[np.argmin(np.linalg.norm((p[rim]-center)*step,axis=1))]]
    sets=[('central original core',center,(1,1)),('native stamp and exterior join',middle,(2,3))]
    chosen=[np.flatnonzero(np.all(np.abs(p-q)<=limit,axis=1)) for _,q,limit in sets]
    indices=np.unique(np.concatenate(chosen))
    oy,ox=p[end][0];yy,xx=np.indices(dry.shape)+box[:2,None,None]
    coast=np.minimum(fields['coast_km'],np.hypot((yy-oy)*step[0],(xx-ox)*step[1]))
    zero=np.zeros(dry.shape,float);datum=float(fields['terminal_ground'])
    base,_,_,network=fine_fields(p,end,fields['hill_share'],zero,zero,bg,coast,step,box,h,w,indices,chart_datum=datum)
    base+=datum
    source=fields|dict(peak_target_m=fields['source_peak_m'],tier_cap_m=fields['r151']['source']['tier_cap_m'])
    before=base.copy(); after=base.copy()
    erode_shape(before,p,indices,source,network,datum,(h,w))
    erode_shape(after,p,indices,fields,network,datum,(h,w))
    moved=before.copy(); transfer_raised_bed(moved,p[indices],fields,(h,w))
    np.testing.assert_allclose(moved,after,rtol=0.,atol=2.e-9)
    peak_i=np.flatnonzero((p[indices]==center).all(axis=1)).item()
    new_peak=fields['peak_target_m']
    assert moved[peak_i,h//2,w//2]==after[peak_i,h//2,w//2]==new_peak
    records=[]
    for (place,q,limit),take in zip(sets,chosen):
        selected=np.searchsorted(indices,take)
        diff=after[selected]-before[selected]
        err=float(np.max(np.abs(moved[selected]-after[selected])))
        assert np.any(diff>0)
        held=diff==0
        np.testing.assert_array_equal(moved[selected][held],before[selected][held])
        records.append(dict(window=place,center_yx=q.tolist(),native_limits=limit,native_fine_samples=len(take)*h*w,
                            altered_samples=int(np.count_nonzero(diff)),retained_exact_samples=int(held.sum()),
                            transfer_maximum_difference_m=err))
    write(args.out/'RAISED_SEAT.json',dict(status='PASS',source_key=key,windows=records,
          exact_effective_summit_m=float(moved[peak_i,h//2,w//2]),valley_network_unchanged=True))


if __name__=='__main__':
    dispatch(main)
