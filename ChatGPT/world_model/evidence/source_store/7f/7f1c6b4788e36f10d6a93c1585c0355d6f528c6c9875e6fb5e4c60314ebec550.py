"""Preserve every physical source-control contact in the Region 121 buffer.

This is an integration inventory, not a bypass of the rejected source plan.
No source fields or growth membership are changed.
"""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain


def arrays(ref):
    p=ROOT/ref['path']; assert file_identity(p)['sha256']==ref['sha256']
    with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    failed=load_json(bound(cfg['inputs']['failed_plan']))
    assert failed['initial_region']==121 and not failed['passed']
    assert [k for k,v in failed['checks'].items() if not v]==['no_unintegrated_bank_or_valley_control']
    old_box=failed['native_bbox'];b=cfg['native_bbox'];h,w=b[1]-b[0],b[3]-b[2]
    assert b[0]<=old_box[0]<old_box[1]<=b[1] and b[2]<=old_box[2]<old_box[3]<=b[3]
    raw=arrays(failed['payload'])
    previous_owned=np.unpackbits(raw['packed_source_ownership'],axis=1,count=old_box[3]-old_box[2],bitorder='little').astype(bool)
    owned=np.zeros((h,w),bool);owned[old_box[0]-b[0]:old_box[1]-b[0],old_box[2]-b[2]:old_box[3]-b[2]]=previous_owned
    terrain=SaralSystemTerrain(bound(cfg['inputs']['terrain']))
    keys=('kind','feature_id','water_m','solid_m','depth_m','minimum_land_m',
          'bank_contributors','bank_core','bank_target_m','bank_source_kind',
          'bank_requires_mean_fit','bank_requires_feature_fit','bank_source_unclassified',
          'bank_feature_fit_applied','valley_grade_applied','valley_grade_target_m')
    saved={k:[] for k in keys};indices=[];ownership=[];scanned=0
    for lo in range(0,h*w,1024):
        flat=np.arange(lo,min(lo+1024,h*w));y=flat//w+b[0];x=flat%w+b[2]
        z=terrain.sample_native(y,x);scanned+=len(flat)
        use=(z['kind']>0)|(z['bank_contributors']>0)|z['valley_grade_applied']|np.isfinite(z['minimum_land_m'])
        if not use.any():continue
        indices.append((y[use]*8192+x[use]).astype(np.int64))
        ownership.append(owned.ravel()[flat[use]])
        for k in keys:saved[k].append(z[k][use])
    a={k:np.concatenate(v) for k,v in saved.items()}
    a.update(native_index=np.concatenate(indices),pre_saddle_source_owned=np.concatenate(ownership),native_bbox=np.asarray(b))
    native={}
    for name,field in (('bank','native_bank_control'),('valley','native_valley_control')):
        control_ref=terrain.record['inputs'][field]
        assert file_identity(ROOT/control_ref['path'])['sha256']==control_ref['sha256']
        control=load_json(ROOT/control_ref['path']);assert control['passed']
        pack=arrays(control['payload']);y,x=pack['native_yx'].T
        use=(y>=b[0])&(y<b[1])&(x>=b[2])&(x<b[3])
        index=(y[use]*8192+x[use]).astype(np.int64)
        for k,v in pack.items():
            if v.ndim>0 and len(v)==len(y):a['approved_'+name+'_'+k]=v[use]
        a['approved_'+name+'_native_index']=index
        native[name]=dict(control=control_ref,payload=control['payload'],all_controls=len(y),buffer_controls=int(use.sum()),
                          owned_controls=int(owned[y[use]-b[0],x[use]-b[2]].sum()))
    index=a['native_index'];bank=a['bank_contributors']>0;valley=a['valley_grade_applied'];wet=a['kind']==1
    target_index=a['approved_bank_native_index'];pos=np.searchsorted(index,target_index)
    present=(pos<len(index));present[present]&=index[pos[present]]==target_index[present]
    control_bank=index[bank]
    # Set membership uses all saved native targets, not the analytic reader's
    # unresolved mean flags. Exact native calibration is authoritative.
    bank_covered=np.isin(control_bank,target_index)
    val_covered=np.isin(index[valley],a['approved_valley_native_index'])
    core=bank&a['bank_core']
    counts=dict(buffer_cells=h*w,scanned_cells=scanned,physical_cells=len(index),
        bank_cells=int(bank.sum()),valley_cells=int(valley.sum()),bank_valley_overlap=int((bank&valley).sum()),
        wet_cells=int(wet.sum()),island_cells=int((a['kind']==2).sum()),finite_floor_cells=int(np.isfinite(a['minimum_land_m']).sum()),
        owned_bank_cells=int((bank&a['pre_saddle_source_owned']).sum()),owned_valley_cells=int((valley&a['pre_saddle_source_owned']).sum()),
        fixed_inner_bank_cells=int(core.sum()),owned_inner_bank_cells=int((core&a['pre_saddle_source_owned']).sum()),
        unresolved_analytic_mean_cells=int(a['bank_requires_mean_fit'].sum()),unresolved_analytic_feature_cells=int(a['bank_requires_feature_fit'].sum()),
        unclassified_bank_cells=int(a['bank_source_unclassified'].sum()),
        bank_without_native_target=int((~bank_covered).sum()),valley_without_native_target=int((~val_covered).sum()))
    checks=dict(full_buffer_scanned=scanned==h*w,source_ownership_count_exact=int(owned.sum())==failed['source_owned_cells'],
        sorted_unique_control_indices=bool(np.all(np.diff(index)>0)),known_physical_kinds=bool(np.isin(a['kind'],(0,1,2)).all()),
        wet_excluded_from_bank_and_valley=not bool((wet&(bank|valley)).any()),
        all_analytic_bank_contacts_have_approved_native_target=bool(bank_covered.all()),
        all_analytic_valley_contacts_have_approved_native_target=bool(val_covered.all()),
        approved_bank_targets_are_observed=bool(present.all()),
        approved_bank_targets_finite=bool(np.isfinite(a['approved_bank_bank_target_m']).all()),
        approved_valley_targets_finite=bool(np.isfinite(a['approved_valley_target_m']).all()),
        no_unclassified_bank_contacts=not bool(a['bank_source_unclassified'].any()),
        wet_never_owned=not bool((wet&a['pre_saddle_source_owned']).any()))
    previous=load_json(bound(cfg['inputs']['previous_inventory']));assert previous['passed']
    old_arrays=arrays(previous['payload']);new_ix=a['native_index'];old_ix=old_arrays['native_index'];loc=np.searchsorted(new_ix,old_ix)
    checks['all_previous_control_indices_present']=bool((loc<len(new_ix)).all() and np.array_equal(new_ix[loc],old_ix))
    checks['all_previous_physical_values_exact']=all(np.array_equal(a[k][loc],old_arrays[k],equal_nan=True) for k in (*keys,'pre_saddle_source_owned'))
    for name in ('bank','valley'):
        prefix='approved_'+name+'_';new_ix=a[prefix+'native_index'];old_ix=old_arrays[prefix+'native_index'];order=np.argsort(new_ix);loc=order[np.searchsorted(new_ix[order],old_ix)]
        checks[name+'_previous_native_targets_exact']=all(np.array_equal(a[k][loc],v,equal_nan=True) for k,v in old_arrays.items() if k.startswith(prefix))
    dest=report.parent/'CARRAND_REGION121_LAND_CONTROLS_v2.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**a)
    out=report.parent/'CARRAND_REGION121_LAND_CONTROLS_v2.json'
    write_new_json(out,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],native_bbox=b,
        measurements=counts,native_targets=native,payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        rejected_source_plan_remains_rejected=True,source_controls_applied=False,terrain_grown=False,
        next='Integrate exact approved native bank and valley targets into the current source carry, preserve absolute headroom and relative fields, and exclude inner-bank holds from movable growth. Prove source ownership and all shared fields before advancing this region.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
