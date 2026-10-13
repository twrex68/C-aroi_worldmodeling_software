"""Certify every native shoreline floor through D47's complete dtype sequence."""
import io
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v4 import bound
from carrand_native_return_v1 import original_return


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    fine=load_json(bound(cfg['inputs']['fine_start']));assert fine['passed']
    with np.load(bound(fine['payload']),allow_pickle=False) as f:
        start=f['z_start'];idx=f['floor_index'];floor=f['floor_m'];own=np.unpackbits(f['packed_owned'],axis=1,count=start.shape[1],bitorder='little').astype(bool)
        yy=f['native_floor_y'];xx=f['native_floor_x'];target=f['native_floor_m'];saved_q0=f['q0'];saved_q1=f['q1'];saved_vq=f['vq']
    model=start.astype(np.float64);model.ravel()[idx]=floor
    returned,operator=original_return(model,cfg['inputs']['driver'],tuple(fine['native_shape']))
    # Independently reconstruct weights and the fully rounded limiting surface.
    fy=start.shape[0]/fine['native_shape'][0];yn=(np.arange(fine['native_shape'][0])+.5)*fy-.5;q0=np.clip(np.floor(yn).astype(int),0,start.shape[0]-1)
    q1=np.clip(q0+1,0,start.shape[0]-1);vq=np.clip(yn-q0,0,1)
    sigma=.5*fy;radius=int(4*sigma+.5);off=np.arange(-radius,radius+1);kernel=np.exp(-.5/sigma**2*off**2);kernel/=kernel.sum()
    finite=np.zeros(start.shape,bool);finite.ravel()[idx]=True
    covered=[];lower=[];weight_sums=[]
    for y,x in zip(yy,xx):
        rows=np.concatenate((np.clip(q0[y]+off,0,start.shape[0]-1),np.clip(q1[y]+off,0,start.shape[0]-1)))
        weights=np.concatenate((kernel*(1-vq[y]),kernel*vq[y]));positive=weights>0
        covered.append(bool((~own[rows[positive],x]|finite[rows[positive],x]).all()))
        values=model[rows,x].astype(np.float32).astype(np.float64)
        lower.append(float(np.sum(weights*values)));weight_sums.append(float(weights.sum()))
    direct=returned[yy,xx].astype(np.float64);independent=np.asarray(lower).astype(np.float32).astype(np.float64)
    old_filtered=ndimage.gaussian_filter1d(model,sigma,axis=0,mode='nearest')
    old_return=(old_filtered[q0[yy],xx]*(1-vq[yy])+old_filtered[q1[yy],xx]*vq[yy]).astype(np.float32).astype(np.float64)
    checks=dict(exact_original_geometry=np.array_equal(q0,saved_q0) and np.array_equal(q1,saved_q1) and np.array_equal(vq,saved_vq),
        every_positive_owned_contributor_bounded=all(covered),nonnegative_unit_weight_sum=not weight_sums or max(abs(np.asarray(weight_sums)-1))<1e-14,
        original_operator_matches_independent_rounded_weights=np.array_equal(direct,independent),
        actual_dtype_sequence_preserves_all_native_floors=bool((direct>=target).all()),
        original_bounds_unchanged=bool((model.ravel()[idx]==floor).all()),no_start_height_raised=bool((floor<=start.ravel()[idx]).all()))
    checks['empty_constraint_semantics_exact']=bool(len(target) or (len(idx)==0 and not finite.any()))
    checks['entire_original_return_finite']=bool(np.isfinite(returned).all())
    payload=report.parent/'CARRAND_FIT_REGION_RETURN_ROUNDING_v2.npz'
    with payload.open('xb') as stream:np.savez_compressed(stream,native_y=yy,native_x=xx,target_m=target,returned_m=direct,independent_m=independent,old_float64_return_m=old_return)
    dest=report.parent/'CARRAND_FIT_REGION_RETURN_ROUNDING_VERIFIED_v2.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],operator=operator,
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),native_floor_cells=len(target),model_floor_cells=len(idx),
        minimum_actual_native_margin_m=float(np.min(direct-target)) if len(target) else None,maximum_change_from_previous_return_check_m=float(np.max(np.abs(direct-old_return))) if len(target) else None,
        floor_constraints_applicable=bool(len(target)),
        original_dtype_return_verified=all(checks.values()),growth_inputs_changed=False,
        scope='Monotone float32 rounding followed by the original positive Gaussian/linear return preserves all native bounds on the simultaneous limiting surface. Every contributing movable cell has a bound; held contributors remain exact. This adds the omitted intermediate engine-delivery rounding; it does not change growth or perform whole fits.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
