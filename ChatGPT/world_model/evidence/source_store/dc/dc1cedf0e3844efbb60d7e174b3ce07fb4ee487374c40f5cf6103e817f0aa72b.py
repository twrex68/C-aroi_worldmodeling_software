"""Append exact finite source context for every intersecting held-pass effect."""
import copy
import hashlib
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    source=load_json(bound(cfg['inputs']['regional_source']));plan=load_json(bound(cfg['inputs']['plan']))
    extension=load_json(bound(cfg['inputs']['extension_plan']));part=load_json(bound(cfg['inputs']['extension_part']))
    assert source['passed'] and plan['passed'] and part['passed']
    b=extension['extended_bbox'];old=source['native_bbox'];shape=(b[1]-b[0],b[3]-b[2])
    assert b[:3]==old[:3] and b[3]>old[3] and len(part['tiles'])==1
    with np.load(bound(source['payload']),allow_pickle=False) as f:prior={k:f[k] for k in f.files if k!='native_bbox'}
    row=part['tiles'][0];strip=row['bbox'];assert strip==[old[0],old[1],old[3],b[3]]
    with np.load(bound(row['payload']),allow_pickle=False) as f:tail={k:f[k] for k in f.files}
    aliases=dict(fixed='saral_design_fixed',wet='carrand_selected_water',island='carrand_island_active',effective_water='carrand_effective_water')
    out={};checks={};cut=old[3]-old[2]
    for k,v in prior.items():
        a=np.empty(shape,v.dtype);a[:,:cut]=v
        if k=='saved_own':a[:,cut:]=False
        else:
            value=tail[aliases.get(k,k)];assert value.dtype==v.dtype and value.shape==(shape[0],shape[1]-cut),k
            a[:,cut:]=value
        out[k]=a;checks[k+'_prior_cells_exact']=np.array_equal(a[:,:cut],v,equal_nan=True)
    active=tail['saral_native_bank_active']|tail['saral_native_valley_active'];core=tail['saral_native_inner_bank']
    checks.update(extension_land_targets_exact=np.array_equal(tail['carrand_reference_m'][active],tail['saral_native_land_target_m'][active]),
        extension_inner_banks_exact=np.array_equal(tail['z_start'][core],tail['saral_native_land_target_m'][core]),
        extension_inner_banks_protected=bool(tail['driver_protect'][core].all()),
        extension_inner_banks_not_water_or_outlets=not bool(tail['driver_outlets'][core].any() or tail['carrand_effective_water'][core].any()),
        prior_ownership_unchanged=int(out['saved_own'].sum())==source['movable_source_cells'],
        fixed_cells_not_owned=not bool((out['fixed']&out['saved_own']).any()),
        all_start_heights_finite=bool(np.isfinite(out['z_start']).all()),
        all_pass_effects_strictly_enclosed=all(b[0]<r['padded_bbox'][0] and r['padded_bbox'][1]<b[1] and b[2]<r['padded_bbox'][2] and r['padded_bbox'][3]<b[3] for r in extension['held_pass_dependencies']))
    payload=report.parent/'CARRAND_REGION121_EXTENDED_SOURCE_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,**out,native_bbox=np.asarray(b))
    fields={k:dict(shape=list(v.shape),dtype=v.dtype.str,sha256=hashlib.sha256(memoryview(np.ascontiguousarray(v)).cast('B')).hexdigest()) for k,v in out.items()}
    with np.load(payload,allow_pickle=False) as f:
        checks['every_saved_extended_field_exact']=all(np.array_equal(f[k],v,equal_nan=True) for k,v in out.items())
    plan_payload=report.parent/'CARRAND_REGION121_EXTENDED_PLAN_v1.npz'
    with plan_payload.open('xb') as f:np.savez_compressed(f,packed_source_ownership=np.packbits(out['saved_own'],axis=1,bitorder='little'),native_bbox=np.asarray(b))
    revised=copy.deepcopy(plan);revised.update(passed=all(checks.values()),native_bbox=b,buffer_cells=out['saved_own'].size,
        held_pass_dependencies=extension['held_pass_dependencies'],previous_plan=cfg['inputs']['plan'],extension_plan=cfg['inputs']['extension_plan'],
        payload=dict(path=plan_payload.relative_to(ROOT).as_posix(),**file_identity(plan_payload)),
        scope='Original selected source component retained exactly; right context extended four columns to include complete effect support of pass 20. All six context passes must be considered before post-saddle component selection.')
    revised['tiles']+=part['tiles'];revised['parts'].append(dict(part=12,tiles=part['tiles']))
    pp=report.parent/'CARRAND_REGION121_EXTENDED_PLAN_v1.json';write_new_json(pp,revised)
    doc=copy.deepcopy(source);doc.update(passed=all(checks.values()),checks=checks,previous_source=cfg['inputs']['regional_source'],
        previous_source_verification_checks=len(source['checks']),native_bbox=b,native_shape=list(shape),complete_source_cells=out['saved_own'].size,
        extension_cells=tail['z_start'].size,fields=fields,held_pass_dependencies=extension['held_pass_dependencies'],
        fixed_inner_bank_cells=int(out['saral_native_inner_bank'].sum()),bank_controls=int(out['saral_native_bank_active'].sum()),
        valley_controls=int(out['saral_native_valley_active'].sum()),fixed_water_cells=int(out['wet'].sum()),
        source_tiles=source['source_tiles']+part['tiles'],payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        extended_plan=dict(path=pp.relative_to(ROOT).as_posix(),**file_identity(pp)),
        scope='Every prior source cell remains exact. One fully exported current-datum context strip supplies all additional fields and all newly inventoried native bank/water controls. Complete pass effects are enclosed; original source ownership has not been widened. Actual held geometry, saddle application and post-saddle ownership still require proof.')
    doc['inputs']=dict(cfg['inputs'],plan=doc['extended_plan'])
    cp=report.parent/'CARRAND_REGION121_EXTENDED_SOURCE_v1.json';write_new_json(cp,doc)
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=cp.relative_to(ROOT).as_posix(),**file_identity(cp))))
