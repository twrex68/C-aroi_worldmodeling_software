"""Current-datum finite context with the verified Carrand pocket carry repair."""
import gc
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v3 import bound
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_final_source_reader_v2 import FinalSourceReader
from carrand_registered_datum_v1 import RegionalDatum,registered
from carrand_source_support_v2 import rebase_stage_c
from carrand_lake_identity_v1 import migrate
from inspect_carrand_source_support_v1 import member_crops
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain
from carrand_driver_water_priority_v1 import apply
from carrand_native_land_priority_v2 import NativeLandPriority


def same_reference(record, canonical):
    assert record['path']==canonical['path'] and record['sha256']==canonical['sha256']
    actual=file_identity(ROOT/canonical['path'])
    assert actual['sha256']==canonical['sha256'] and actual['bytes']==canonical['bytes']
    if 'bytes' in record:assert record['bytes']==actual['bytes']


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():assert file_identity(ROOT/ref['path'])['sha256']==ref['sha256']
    plan=read(cfg['inputs']['plan']);part=next(p for p in plan['parts'] if p['part']==cfg['part']);assert plan['passed']
    prior=read(cfg['inputs']['background_profile']);inp=prior['inputs']
    for ref in inp.values():assert file_identity(ROOT/ref['path'])['sha256']==ref['sha256']
    binding=read(inp['source_binding']);reader=FinalSourceReader(binding,prior['dy_km'],prior['dx_km']);datum=RegionalDatum(read(inp['datum_binding']))
    terrain=SaralSystemTerrain(ROOT/cfg['inputs']['terrain']['path'])
    bank=read(cfg['inputs']['native_bank_control']);valley=read(cfg['inputs']['native_valley_control'])
    assert bank['passed'] and valley['passed'] and bank['approved'] and valley['approved']
    same_reference(terrain.record['inputs']['native_bank_control'],cfg['inputs']['native_bank_control'])
    same_reference(terrain.record['inputs']['native_valley_control'],cfg['inputs']['native_valley_control'])
    native_land=NativeLandPriority(arrays(bank['payload']),arrays(valley['payload']))
    levels=arrays(read(inp['northern_levels'])['payload']);north=arrays(read(inp['northern_partition'])['payload']);ledger=read(inp['identities'])
    with np.load(ROOT/inp['scaffold']['path'],allow_pickle=False) as f:shore=f['native_shore_index'];shore_floor=f['native_shore_minimum_m']
    sy=shore//datum.shape[1]+datum.origin[0];sx=shore%datum.shape[1]+datum.origin[1]
    lands=member_crops(ROOT/binding['inputs']['partition']['path'],'land_final',[t['bbox'] for t in part['tiles']])
    records=[];checks={};total=0
    for tile,land in zip(part['tiles'],lands):
        b=tile['bbox'];fields,stats=reader.rectangle(b);shape=fields['z_start'].shape
        yy,xx=np.mgrid[b[0]:b[1],b[2]:b[3]];yf,xf=yy.ravel(),xx.ravel()
        pieces=[]
        for start in range(0,len(yf),1024):pieces.append(terrain.sample_native(yf[start:start+1024],xf[start:start+1024]))
        physical={k:np.concatenate([a[k] for a in pieces]).reshape(shape) for k in ('kind','feature_id','solid_m','water_m','depth_m','minimum_land_m','bank_contributors','valley_grade_applied')};del pieces
        wet=physical['kind']==1;isl=physical['kind']==2
        target,bank_active,valley_active,bank_core=native_land.rectangle(b)
        assert np.array_equal(bank_active,physical['bank_contributors']>0) and np.array_equal(valley_active,physical['valley_grade_applied'])
        assert not ((bank_active|valley_active)&(wet|isl)).any()
        dry=land&~np.isin(fields['cls'],(0,1,2,3))&(fields['lake_id']==0)&~wet&~isl
        support=datum.rectangle(b);minimum=np.full(shape,-np.inf,np.float32)
        use=(sy>=b[0])&(sy<b[1])&(sx>=b[2])&(sx<b[3]);minimum[sy[use]-b[0],sx[use]-b[2]]=shore_floor[use]
        nm=registered(levels['dry_bank_minimum_m'],levels['native_origin_yx'],b,np.nan);use=np.isfinite(nm)&dry;minimum[use]=np.maximum(minimum[use],nm[use])
        use=np.isfinite(physical['minimum_land_m'])&dry;minimum[use]=np.maximum(minimum[use],physical['minimum_land_m'][use]);minimum[wet|isl]=-np.inf
        allowed=dry&(support['blend_weight']>0)
        support.update(eligible_land=allowed,selected_water=wet,water_surface_m=physical['water_m'],minimum_land_height_m=minimum,binding=inp['datum_binding'])
        current,summary=rebase_stage_c(fields,fields['reference'],fields['cls'],support)
        current=native_land.apply(current,b)
        current['z_start'][isl]=physical['solid_m'][isl];current['carrand_reference_m'][isl]=physical['solid_m'][isl];current['cls'][isl]=12;current['protect'][isl]=True
        ids=migrate(fields['lake_id'],physical['kind'],physical['feature_id'],registered(north['feature_code'],north['native_origin_yx'],b),ledger)
        pr=apply(current['cls'],current['protect'],current['outlets'],wet,isl)
        pr['protect'][bank_core]=True;pr['outlets'][bank_core]=False;pr['water'][bank_core]=False
        current.update(legacy_lake_id=fields['lake_id'],legacy_cls=fields['cls'],legacy_reference_m=fields['reference'],legacy_outlets=fields['outlets'],
                       lake_id=ids['lake_id'],carrand_lake_id=ids['lake_id'],carrand_water_body_code=ids['water_body_code'],carrand_water_surface_m=physical['water_m'],carrand_water_bed_m=physical['solid_m'],carrand_water_depth_m=physical['depth_m'],carrand_water_feature_id=physical['feature_id'],
                       carrand_island_active=isl,carrand_minimum_land_height_m=minimum,saral_design_fixed=wet|isl|bank_core,saral_fixed_bank=isl|bank_core,saral_design_target_m=current['z_start'].copy(),
                       carrand_effective_water=pr['water'],driver_protect=pr['protect'],driver_outlets=pr['outlets'],native_bbox=np.array(b))
        c=dict(finite_start=bool(np.isfinite(current['z_start']).all()),floors_met=bool(np.all(current['z_start']>=minimum-.002)),water_outlets=bool(pr['outlets'][wet].all()),islands_not_outlets=not bool(pr['outlets'][isl].any()),water_targets_exact=np.array_equal(current['z_start'][wet],physical['water_m'][wet].astype(np.float32)))
        c.update(bank_and_valley_reference_exact=np.array_equal(current['carrand_reference_m'][bank_active|valley_active],target[bank_active|valley_active]),inner_bank_height_exact=np.array_equal(current['z_start'][bank_core],target[bank_core]),inner_banks_protected=bool(pr['protect'][bank_core].all()),inner_banks_not_outlets=not bool(pr['outlets'][bank_core].any()),inner_banks_not_water=not bool(pr['water'][bank_core].any()))
        checks.update({tile['id']+'_'+k:bool(v) for k,v in c.items()});assert all(c.values()),c
        payload=report.parent/(tile['id']+'_source_v1.npz')
        with payload.open('xb') as f:np.savez_compressed(f,**current)
        total+=payload.stat().st_size;assert total<125*1048576
        records.append(dict(**tile,source_context=stats,bank_cells=int(bank_active.sum()),valley_cells=int(valley_active.sum()),inner_bank_cells=int(bank_core.sum()),water_cells=int(wet.sum()),island_cells=int(isl.sum()),floor_cells=int(np.isfinite(minimum).sum()),carry=summary,payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload))))
        del current,fields,physical,support;gc.collect()
    dest=report.parent/'CARRAND_PREPARATION_CONTEXT_PART_v4.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],part=cfg['part'],tiles=records,array_bytes=total,full_driver_prepared=False,terrain_grown=False,scope='Surrounding source context only, in current datum with explicit water/island semantics. No new growth cells; all original source payloads retained.'))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
