"""Full historical Saral core proof using fresh complete-context source fields."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_final_source_reader_v2 import FinalSourceReader
from carrand_registered_datum_v1 import RegionalDatum
from carrand_source_support_v2 import rebase_stage_c
from carrand_native_land_priority_v1 import NativeLandPriority
from inspect_carrand_region121_land_controls_v1 import arrays


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    inventory=load_json(bound(cfg['inputs']['inventory']));assert inventory['passed']
    controls=arrays(inventory['payload']);land=NativeLandPriority(controls)
    old=load_json(bound(cfg['inputs']['prior_design']));witness=arrays(old['payload']);box=old['native_bbox']
    background=load_json(bound(cfg['inputs']['background_profile']));binding=load_json(bound(background['inputs']['source_binding']))
    reader=FinalSourceReader(binding,background['dy_km'],background['dx_km'])
    fields,stats=reader.rectangle(box)
    datum=RegionalDatum(load_json(bound(background['inputs']['datum_binding'])))
    support=datum.rectangle(box)
    wet=witness['carrand_selected_water'];dry=~np.isin(fields['cls'],(0,1,2,3))&(fields['lake_id']==0)&~wet
    floor=np.full(wet.shape,-np.inf,np.float32)
    support.update(eligible_land=dry&(support['blend_weight']>0),selected_water=wet,
                   water_surface_m=witness['carrand_water_surface_m'],minimum_land_height_m=floor,
                   binding=background['inputs']['datum_binding'])
    current,summary=rebase_stage_c(fields,fields['reference'],fields['cls'],support)
    out=land.apply(current,box)
    bank=out['saral_native_bank_active'];valley=out['saral_native_valley_active'];active=bank|valley;core=out['saral_native_inner_bank']
    target=out['saral_native_land_target_m'];before=current['carrand_reference_m'].astype(float)
    expected=current['z_start'].astype(float).copy();expected[active]+=target[active]-before[active];expected[core]=target[core]
    checks=dict(all_1062_valley_controls_present=int(valley.sum())==1062,
        all_2711_historical_bank_controls_present=int(bank.sum())==2711,
        bank_mask_exact=np.array_equal(bank,np.isfinite(witness['saral_bank_target_m'])),
        inner_bank_hold_exact=np.array_equal(core,witness['saral_fixed_bank']),
        approved_targets_exact=np.array_equal(target[active],witness['saral_design_target_m'][active]),
        initial_reference_shift_exact=np.array_equal(out['z_start'],expected),
        active_reference_exact=np.array_equal(out['carrand_reference_m'][active],target[active]),
        inner_bank_initial_exact=np.array_equal(out['z_start'][core],target[core]),
        water_unchanged=np.array_equal(out['z_start'][wet],current['z_start'][wet]),
        no_wet_land_overlap=not bool((wet&active).any()),finite_start=bool(np.isfinite(out['z_start']).all()))
    for k in ('u_shape','k_mult','d_mult','acc_crit_km2','family','upl_type','upl_group','lem_extra','protect','outlets','pass_col','canyon_h'):
        checks[k+'_exact']=np.array_equal(out[k],current[k])
    absolute=(('z_start',np.ones(wet.shape,bool)),('ceiling',np.isfinite(current['ceiling'])),
              ('upl_mean',current['upl_type']>0),('upl_peak',current['upl_type']>0),
              ('lone_target',current['lone_target']>0),('canyon_base',current['canyon_h']>0))
    errors={}
    for k,domain in absolute:
        checks[k+'_outside_controls_exact']=np.array_equal(out[k][~active],current[k][~active])
        use=active&domain
        if k=='z_start':use&=~core
        error=float(np.max(np.abs((out[k][use]-out['carrand_reference_m'][use])-(current[k][use].astype(float)-before[use])),initial=0))
        errors[k]=error;checks[k+'_reference_headroom_preserved']=error<1e-9
    finite=np.isfinite(out['ceiling']);checks['planetary_cap_retained']=bool((out['ceiling'][finite]<=8424).all())
    # Genuine legacy source fields are a witness, not a substituted source.
    legacy=load_json(bound(cfg['inputs']['prior_source']));prior=arrays(legacy['payload'])
    source_differences={}
    for k in ('u_shape','k_mult','d_mult','acc_crit_km2','z_start','ceiling','family','upl_type','upl_group','lem_extra','protect'):
        if not np.array_equal(fields[k],prior[k]):source_differences[k]=int(np.count_nonzero(fields[k]!=prior[k]))
    checks['fresh_source_matches_verified_core']=not source_differences
    dest=report.parent/'CARRAND_REGION121_LAND_CARRY_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,native_bbox=np.asarray(box),**out)
    cp=report.parent/'CARRAND_REGION121_LAND_CARRY_v1.json'
    write_new_json(cp,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],native_bbox=box,
        source_context=stats,source_carry=summary,source_differences=source_differences,headroom_error_m=errors,
        measurements=dict(cells=wet.size,bank_cells=int(bank.sum()),valley_cells=int(valley.sum()),inner_bank_cells=int(core.sum())),
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        source_prototype_verified=True,full_region_exported=False,driver_holds_integrated=False,terrain_grown=False,
        next='Use this native-priority operation in every regional source/context export; prove full-buffer coverage, source ownership, exact shared fields, and actual downstream inner-bank holds.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=cp.relative_to(ROOT).as_posix(),**file_identity(cp))))