"""Apply unedited D47 saddles with certified full-sheet nonlocal operands."""
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound
from carrand_held_saddles_v1 import apply, digest, OUTPUTS, SOURCE_NAMES


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    geo=load_json(bound(cfg['inputs']['held_geometry']));donor=load_json(bound(cfg['inputs']['saddle_donors']))
    assert geo['passed'] and donor['passed']
    assert geo['inputs']['regional_source']==donor['inputs']['regional_source']==cfg['inputs']['regional_source']
    env,f,b,meta=apply(cfg);h,w=f['cls'].shape
    before_dom=~f['driver_protect']&(f['u_shape']>0)&(np.isin(f['cls'],(4,5,6,11))|f['lem_extra'])
    boxes=[r['metadata']['bbox'] for r in geo['records'] if r['metadata']['skip'] is None]
    effect=np.zeros((h,w),bool)
    for bb in boxes:effect[bb[0]-b[0]:bb[1]-b[0],bb[2]-b[2]:bb[3]-b[2]]=True
    checks=dict(original_source_unchanged=meta['source_arrays_unchanged'],original_saddle_arithmetic_unedited=not meta['arithmetic_statements_modified'],
        same_complete_source_context=b==geo['native_bbox']==donor['native_bbox'],
        exact_candidate_and_shaped_counts=len(env['ps_all'])==geo['held_candidates'] and len(env['ps_rows'])==geo['shaped'],
        fixed_controls_disjoint_from_actual_saddle_masks=not bool(((env['ps_rel']|env['ps_crest']|env['ps_spur']|env['ps_uzone'])&f['fixed']).any()))
    with np.load(bound(donor['payload']),allow_pickle=False) as z:
        a={k:z[k] for k in z.files}
    iy,ix=a['native_index']//8192-b[0],a['native_index']%8192-b[2]
    actual=(np.flatnonzero(env['ps_rel'])//w+b[0])*8192+np.flatnonzero(env['ps_rel'])%w+b[2]
    checks['all_and_only_certified_released_cells']=np.array_equal(actual,a['native_index'])
    for key,old in (('km','k_mult'),('dmf','d_mult'),('accf','acc_crit_km2'),('fam','family')):
        target=a[old]*env['PASS_APP_K'] if key=='km' else a[old]
        checks[key+'_released_donor_values_exact']=np.array_equal(env[key][iy,ix],target)
    checks['released_uplift_exact']=bool((env['u'][iy,ix]==np.float32(env['PASS_U'])).all())
    for key,old in SOURCE_NAMES.items():
        checks[key+'_unchanged_outside_complete_pass_support']=np.array_equal(env[key][~effect],f[old][~effect].astype(env[key].dtype),equal_nan=True)
    checks['protected_crests_and_spurs']=bool(env['prot'][env['ps_crest']|env['ps_spur']].all())
    checks['released_approaches_unprotected']=not bool(env['prot'][env['ps_rel']].any())
    checks['held_cells_not_in_post_saddle_domain']=not bool((env['dom']&(env['ps_crest']|env['ps_spur'])).any())
    checks['fixed_values_equal_original_driver_representation']=all(np.array_equal(env[k][f['fixed']],f[old][f['fixed']].astype(env[k].dtype),equal_nan=True) for k,old in SOURCE_NAMES.items())
    rounding=np.abs(env['zs'][f['fixed']].astype(float)-f['z_start'][f['fixed']].astype(float))
    checks['fixed_height_difference_only_float32_rounding']=bool((rounding<=np.abs(np.spacing(f['z_start'][f['fixed']].astype(np.float32))).astype(float)/2).all())
    checks['all_existing_native_shore_floors_preserved']=bool(np.all(env['zs']>=f['carrand_minimum_land_height_m']-.002))
    checks['finite_heights_and_coefficients']=all(np.isfinite(env[k]).all() for k in ('zs','u','km','dmf','accf'))
    near=ndimage.distance_transform_edt(~env['dom'])<=4
    labels,_=ndimage.label(near,np.ones((3,3),bool))
    seeds=f['saved_own']&env['dom'];ids=np.unique(labels[seeds])
    connected=np.isin(labels,ids);selected=env['dom']&connected
    checks['post_saddle_components_have_positive_ids']=bool(len(ids)>0 and (ids>0).all())
    checks['all_affected_components_fully_enclosed']=not bool(connected[0].any() or connected[-1].any() or connected[:,0].any() or connected[:,-1].any())
    checks['new_selected_cells_only_released_pass_cells']=not bool((selected&~f['saved_own']&~env['ps_rel']).any())
    checks['all_remaining_original_members_selected']=bool(selected[f['saved_own']&env['dom']].all())
    arrays={k:env[k] for k in OUTPUTS}
    arrays.update(initial_source_domain=before_dom,initial_source_owned=f['saved_own'],post_saddle_selected=selected,effect_support=effect)
    added=[]
    for row in env['ps_rows']:
        match=next(r for r in geo['records'] if r['metadata']['id']==row['id'])
        label=match['global_label'];zkey=f'pass_{label:03d}_z0';rkey=f'pass_{label:03d}_released'
        arrays[zkey]=row['z0'];arrays[rkey]=row['rel']
        added.append(dict(global_label=label,bbox=row['bbox'],z0=zkey,released=rkey,rim_held_cells=row['rim_held_px']))
    payload=report.parent/'CARRAND_HELD_SADDLES_APPLIED_v2.npz'
    with payload.open('xb') as z:np.savez_compressed(z,**arrays)
    fields={k:dict(shape=list(v.shape),dtype=v.dtype.str,sha256=digest(v)) for k,v in arrays.items()}
    with np.load(payload,allow_pickle=False) as z:checks['all_saved_arrays_exact']=all(digest(z[k])==v['sha256'] for k,v in fields.items())
    counts={k:int(env[k].sum()) for k in ('ps_rel','ps_crest','ps_spur','ps_uzone')}
    counts.update(initial_source_owned=int(f['saved_own'].sum()),post_saddle_selected=int(selected.sum()),
                  newly_selected=int((selected&~f['saved_own']).sum()),removed_from_selected=int((f['saved_own']&~selected).sum()),
                  post_saddle_connected_components=len(ids),selected_released_cells=int((selected&env['ps_rel']).sum()),context_released_cells=int((~selected&env['ps_rel']).sum()),fixed_cells_in_padded_effect_boxes=int((effect&f['fixed']).sum()))
    doc=report.parent/'CARRAND_HELD_SADDLES_APPLIED_v2.json'
    write_new_json(doc,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],noises=cfg['noises'],
        native_bbox=b,native_shape=[h,w],fields=fields,counts=counts,working_start_dtype=env['zs'].dtype.str,fixed_height_rounding_max_m=float(rounding.max(initial=0)),authoritative_source_targets_preserved=True,shaped_records=added,execution=meta,
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),saddle_heights_applied=True,
        post_saddle_component_closure_verified=checks['all_affected_components_fully_enclosed'],actual_growth_ownership_verified=False,
        full_driver_prepared=False,terrain_grown=False,
        scope='Original D47 saddle statements applied with unchanged arithmetic, certified global-moment noise and complete range donors. Start heights, ceilings, coefficient changes, held/released masks, approach uplift fading, and post-saddle component selection anchored only to the original region retained. Other context passes are computed but do not seed unrelated erosion ownership. Fixed values must equal the original driver representation exactly; only measured float32 rounding is admitted, while source targets remain preserved. Later transient preparation, final growth ownership, fine-grid proof, erosion, pass fits and terrain acceptance remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=doc.relative_to(ROOT).as_posix(),**file_identity(doc))))
