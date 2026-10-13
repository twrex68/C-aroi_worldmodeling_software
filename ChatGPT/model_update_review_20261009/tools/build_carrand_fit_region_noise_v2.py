"""Preserve original full-sheet moments and raw preparation noise support.

Family-K operands stay unclipped: the driver clips their combined field only.
"""
import hashlib
import sys
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def digest(a):return hashlib.sha256(memoryview(np.ascontiguousarray(a)).cast('B')).hexdigest()


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    support=load_json(bound(cfg['inputs']['preparation_support']));assert support['passed']
    assert load_json(bound(cfg['inputs']['donors_verified']))['passed']
    box=support['proposed_context_bbox'];spec=cfg['noise'];shape=(7572,8192)
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_noise_v1 as noise
    import cearoi_s12_sheet_geom_v2 as geometry
    assert file_identity(noise.__file__)=={k:cfg['inputs']['noise_source'][k] for k in ('sha256','bytes')}
    step=float(np.mean(geometry.sheet_geom('lp',*shape).mean_step_km()))
    field=noise.value_noise(shape,max(2.,spec['scale_km']/step),*spec['keys'],octaves=spec['octaves']).astype(np.float32)
    mu=field.mean();sd=max(float(field.std()),1e-9);raw_hash=digest(field)
    selected=field[box[0]:box[1],box[2]:box[3]].copy()
    unit=(selected-mu)/sd
    is_k=spec['keys'][2]=='family_k'
    if not is_k:unit=np.clip(unit,-2.5,2.5)
    checks=dict(exact_full_sheet_shape=field.shape==shape,finite_full_sheet=bool(np.isfinite(field).all()),
        raw_float32_preserved=selected.dtype==np.float32,cast_before_global_moments=True,
        family_k_not_individually_clipped=not is_k or np.array_equal(unit,(selected-mu)/sd),
        full_context_support=selected.shape==(box[1]-box[0],box[3]-box[2]))
    reference=cfg['inputs'].get('noise_reference');overlap_cells=0
    if reference:
        prior=load_json(bound(reference));assert prior['passed'] and prior['spec']==spec
        checks['global_field_matches_prior']=raw_hash==prior['global_float32_value_sha256']
        checks['global_moments_match_prior']=float(mu)==prior['global_driver_mean_float32'] and sd==prior['global_driver_std_float32']
        oldbox=prior['native_bbox'];b=[max(box[0],oldbox[0]),min(box[1],oldbox[1]),max(box[2],oldbox[2]),min(box[3],oldbox[3])]
        if b[0]<b[1] and b[2]<b[3]:
            with np.load(bound(prior['payload']),allow_pickle=False) as z:old=z['unit_noise'][b[0]-oldbox[0]:b[1]-oldbox[0],b[2]-oldbox[2]:b[3]-oldbox[2]]
            current=unit[b[0]-box[0]:b[1]-box[0],b[2]-box[2]:b[3]-box[2]]
            checks['every_overlap_value_exact']=np.array_equal(current,old);overlap_cells=current.size
    global_cells=field.size;del field
    out=report.parent/'CARRAND_FIT_REGION_NOISE_v2.npz'
    with out.open('xb') as f:np.savez_compressed(f,raw_noise=selected,driver_normalized_noise=unit,native_bbox=np.array(box))
    hashes={k:dict(dtype=v.dtype.str,shape=list(v.shape),sha256=digest(v)) for k,v in dict(raw_noise=selected,driver_normalized_noise=unit).items()}
    with np.load(out,allow_pickle=False) as z:checks['saved_operands_exact']=all(digest(z[k])==r['sha256'] for k,r in hashes.items())
    checks['bounded_payload']=out.stat().st_size<126*1048576
    checks={k:bool(v) for k,v in checks.items()}
    dest=report.parent/'CARRAND_FIT_REGION_NOISE_v2.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],spec=spec,native_bbox=box,native_shape=list(shape),
        global_cells=global_cells,global_float32_sha256=raw_hash,driver_moment_dtype='<f4',driver_mean=float(mu),driver_std=sd,
        mean_step_km=step,reference_overlap_cells=overlap_cells,fields=hashes,payload=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),
        full_driver_prepared=False,scope='Original seeded full-LP noise with float32 global moments. Raw support and exact driver-normalized operands retained. Family-K operands are standardized but not individually clipped; the unedited driver combines them before clipping. Other fields match prior full-sheet hashes and moments.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
