"""Independent strip replay of all geometry bytes and execution-policy checks."""
import copy
import hashlib
import sys
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v2 import validate_policy
sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_native_geom_v1 as G
import cearoi_metric_v1 as M


def worker(report, profile):
    cfg=load_json(profile)
    for key, ref in cfg['inputs'].items(): assert file_identity(ROOT/ref['path'])['sha256']==ref['sha256'], key
    receipt=load_json(ROOT/cfg['inputs']['receipt']['path']); doc=load_json(ROOT/cfg['inputs']['geometry']['path'])
    b=doc['bbox']; nt=G.NativeTransform.from_json(ROOT/doc['inputs']['registration']['path'])
    c0,cy,cx=nt.lat_affine(); J=nt.jacobian(); wh,ww=nt.world_shape
    ns=2*M.WORLD_LAT_MAX/wh*M.KM_PER_DEG; equator=360./ww*M.KM_PER_DEG
    sums={k:hashlib.sha256() for k in doc['geometry']}; mins={k:np.inf for k in sums}; maxs={k:-np.inf for k in sums}
    # Independent analytic construction, never calling the producer geometry.
    # Preserve original floating-point operation order for an exact byte oracle.
    for y in range(b[0],b[1],48):
        latitude=c0+cy*np.arange(y,min(y+48,b[1]),dtype=np.float64)[:,None]+cx*np.arange(b[2],b[3],dtype=np.float64)[None,:]
        ew=equator*np.cos(np.radians(latitude)); yy=np.full(ew.shape,ns*J[0,0]); yx=np.full(ew.shape,ns*J[0,1])
        xy=ew*J[1,0]; xx=ew*J[1,1]
        oracle=dict(gyy=yy.astype('f4'),gyx=yx.astype('f4'),gxy=xy.astype('f4'),gxx=xx.astype('f4'),area_km2=np.abs(yy*xx-yx*xy))
        for key,a in oracle.items():
            sums[key].update(memoryview(a).cast('B')); mins[key]=min(mins[key],float(a.min())); maxs[key]=max(maxs[key],float(a.max()))
    checks={key+'_all_bytes_exact':sums[key].hexdigest()==r['sha256'] for key,r in doc['geometry'].items()}
    checks.update({key+'_bounds_exact':mins[key]==r['minimum'] and maxs[key]==r['maximum'] for key,r in doc['geometry'].items()})
    jobcfg=load_json(ROOT/cfg['inputs']['job_profile']['path']); policy,_=validate_policy(jobcfg)
    rejected=[]
    for label,change in (('unapproved_scope',dict(scope_id='other-sheet')),('unknown_phase',dict(phase='rollout')),('growth_without_readiness',dict(phase='growth'))):
        invalid=copy.deepcopy(jobcfg); invalid['execution'].update(change)
        try: validate_policy(invalid)
        except ValueError: rejected.append(label)
    limits=load_json(policy)['limits']; account=receipt['accounting']
    checks.update(scoped_limits_applied=receipt['limits']==limits and account['applied_memory_limit_bytes']==limits['memory_bytes'],
        job_stopped=account['active_processes']==0 and receipt['exit_code']==0,
        affinity_single_cpu=int(account['applied_affinity_mask']).bit_count()==1,
        measured_peak_within_cap=account['reported_peak_job_memory_bytes']<limits['memory_bytes'],
        elapsed_and_output_within_cap=receipt['seconds']<limits['wall_seconds'] and receipt['final_output_bytes']<limits['output_bytes'],
        all_invalid_policy_cases_rejected=len(rejected)==3,
        ordinary_policy_unchanged=file_identity(ROOT/'ChatGPT/world_model/profiles/bounded_host_policy_v1.json')['sha256']=='0af8ca7a40dcfb2d0551d144351e9a9e201886e5180fe1a459b73b569da62e85',
        no_growth_or_terrain_mutation=not doc['full_growth_launched'] and not doc['terrain_arrays_modified'])
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_NORTHERN_GEOMETRY_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,cells=doc['cells'],all_five_geometry_fields_byte_exact=True,
        original_geometry_peak_job_mib=account['reported_peak_job_memory_bytes']/1048576.,original_geometry_seconds=receipt['seconds'],
        fiso=doc['fiso'],rejected_policy_cases=rejected,terrain_grown=False,
        scope='Independent analytic strip reconstruction hashes every returned full-geometry byte; checks enforced job bounds and rejects wrong scope, unknown phase and premature growth. Full driver resampling/solver memory remains unmeasured.'))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
