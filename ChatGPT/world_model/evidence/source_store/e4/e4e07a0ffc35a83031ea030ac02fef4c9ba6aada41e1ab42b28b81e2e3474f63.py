"""Carry the approved separate water/land datums into one complete source core."""
import ast
import io
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import carrand_source_support_v2 as carry
from prove_carrand_source_carry_v3 import statement


def worker(report,profile):
    cfg=load_json(profile)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    source=read(cfg['inputs']['source']);support=read(cfg['inputs']['support']);assert source['passed'] and support['passed']
    win=next(r for r in source['domains'] if r['id']==cfg['domain']);sr=next(r for r in support['domains'] if r['id']==cfg['domain'])
    assert sr['source']==win['payload'] and sr['bbox']==win['bbox']
    original=arrays(win['payload']);pack=arrays(sr['payload']);box=win['bbox'];shape=original['cls'].shape
    pack['binding']=dict(source=win['payload'],support=sr['payload'],inputs=cfg['inputs'])
    excluded={'cls','legacy_lake_id','reference_m','native_bbox'}
    fields={k:v for k,v in original.items() if k not in excluded}
    scope=dict(CARRAND=carry,carrand_fields=fields,z_rec=original['reference_m'],cls=original['cls'],carrand_support=pack)
    statement(ROOT/cfg['inputs']['producer']['path'],'CARRAND.rebase_stage_c',scope);out=scope['carrand_fields']
    out.update(cls=original['cls'],legacy_lake_id=original['legacy_lake_id'],legacy_reference_m=original['reference_m'],native_bbox=np.asarray(box,np.int32),
        carrand_minimum_land_height_m=pack['minimum_land_height_m'],carrand_water_feature_id=pack['water_feature_id'],
        carrand_water_surface_m=pack['water_surface_m'],carrand_water_bed_m=pack['water_bed_m'],
        carrand_lake_id=pack['production_lake_id'],carrand_water_body_code=pack['water_body_code'],carrand_lake_identity_active=pack['lake_identity_active'])
    active=out['carrand_support_active'];wet=pack['selected_water'];land=pack['eligible_land'];feature=land&~out['carrand_plain_active']
    checks={'actual_source_boundary_used':scope['carrand_report']['schema']=='carrand-source-carry-v2',
        'relative_process_and_ownership_fields_exact':all(np.array_equal(out[k],fields[k]) for k in ('u_shape','k_mult','d_mult','acc_crit_km2','family','upl_type','upl_group','canyon_h','protect','outlets','lem_extra','pass_col')),
        'outside_support_source_fields_exact':all(np.array_equal(out[k][~active],v[~active],equal_nan=True) for k,v in fields.items()),
        'all_wet_initial_levels_exact_at_source_precision':np.array_equal(out['z_start'][wet],pack['water_surface_m'][wet].astype(out['z_start'].dtype)),
        'all_wet_physical_levels_exact':np.array_equal(out['carrand_water_surface_m'][wet],pack['water_surface_m'][wet]),
        'all_wet_beds_separate_and_exact':np.array_equal(out['carrand_water_bed_m'][wet],pack['water_bed_m'][wet]),
        'source_water_protected_and_zero_uplift':bool(out['protect'][wet].all() and np.all(out['u_shape'][wet]==0)),
        'source_current_reference_finite':bool(np.isfinite(out['carrand_reference_m']).all()),
        'source_initial_heights_finite':bool(np.isfinite(out['z_start']).all()),
        'dry_shore_floor_survives_carry':bool(np.all(out['z_start'][land]>=pack['minimum_land_height_m'][land]-.002) and np.all(out['carrand_reference_m'][land]>=pack['minimum_land_height_m'][land]-.002)),
        'mapped_features_not_flattened_into_plains':not bool((out['carrand_plain_active']&((out['upl_type']>0)|out['lem_extra']|np.isin(out['cls'],(4,5,6)))).any())}
    for key in ('z_start','ceiling','upl_mean','upl_peak','lone_target'):
        domain=feature&np.isfinite(fields[key])
        if key in ('upl_mean','upl_peak'):domain&=fields['upl_type']>0
        if key=='lone_target':domain&=fields['lone_target']>0
        checks[key+'_feature_shift_consistent']=bool(np.all(np.abs((out[key][domain].astype(float)-fields[key][domain].astype(float))-out['carrand_feature_shift_m'][domain])<.002))
    high=np.maximum(fields['z_start'].astype(float),original['reference_m'].astype(float));fin=np.isfinite(fields['ceiling']);high[fin]=np.maximum(high[fin],fields['ceiling'][fin])
    for key,domain in (('upl_mean',fields['upl_type']>0),('upl_peak',fields['upl_type']>0),('lone_target',fields['lone_target']>0)):high[domain]=np.maximum(high[domain],fields[key][domain])
    requested=pack['blend_weight']*np.maximum(pack['target_base_m'].astype(float)-pack['baseline_base_m'].astype(float),0.)
    requested=np.maximum(requested,pack['minimum_land_height_m']-np.minimum(fields['z_start'],original['reference_m']))
    capped=feature&(requested>np.maximum(8424-high,0.)+1e-6)
    checks['planetary_cap_respected']=bool(np.all(out['ceiling'][feature&fin]<=np.maximum(8424.,fields['ceiling'][feature&fin])))
    checks['current_lake_id_distinct_from_legacy_merged_id']=bool(np.all(out['carrand_lake_id'][wet&(pack['water_feature_id']==2)]==7) and np.all(out['carrand_lake_id'][wet&(pack['water_feature_id']==3)]==8))
    assert all(checks.values()),checks
    buf=io.BytesIO();np.savez_compressed(buf,**out);data=buf.getvalue();assert len(data)<7*1024*1024
    dest=report.parent/(cfg['domain']+'_carried_source_v1.npz')
    with dest.open('xb') as f:f.write(data)
    result=report.parent/'CARRAND_CONTACT_CARRIED_SOURCE_v1.json'
    write_new_json(result,dict(passed=True,inputs=cfg['inputs'],id=cfg['domain'],bbox=box,checks=checks,summary=scope['carrand_report'],
        planetary_cap_limited_cells=int(capped.sum()),production_lake_counts=sr['production_lake_counts'],
        source_legacy_lake_ids=np.unique(original['legacy_lake_id']).tolist(),payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='Current separate water surfaces, beds and production lake/body IDs plus source-stage land datum carry. Relative terrain fields and protected source flags preserved. Complete driver groups/growth/fits, downstream identity consumers and summit/receiving clearance remain unproven.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=result.relative_to(ROOT).as_posix(),**file_identity(result))))


def launch(entry,profile):
    roots=(Path(__file__).parent,ROOT/'v3_new_world/modeling/scripts');seen=set();queue=[Path(entry),Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()),None)
                if child is not None and child not in seen:seen.add(child);queue.append(child)
    return run(entry,profile,lambda report:worker(report,profile),extra_sources=tuple(sorted(seen)))
