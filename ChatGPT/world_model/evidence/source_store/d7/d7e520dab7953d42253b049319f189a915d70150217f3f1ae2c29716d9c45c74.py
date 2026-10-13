"""Independent retained-operand checks and original saddle replay in a new frame."""
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound
from carrand_held_saddles_v1 import apply, load_source, digest, OUTPUTS, SOURCE_NAMES


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    app=load_json(bound(cfg['inputs']['saddle_application']));geo=load_json(bound(cfg['inputs']['held_geometry']))
    assert app['passed'] and geo['passed'] and app['noises']==cfg['noises']
    assert app['inputs']['regional_source']==cfg['inputs']['regional_source']
    b=app['native_bbox'];alt=geo['alternate_context_bbox'];sl=(slice(alt[0]-b[0],alt[1]-b[0]),slice(alt[2]-b[2],alt[3]-b[2]))
    with np.load(bound(app['payload']),allow_pickle=False) as z:a={k:z[k] for k in z.files}
    checks=dict(retained_arrays_and_dtypes_exact=all(digest(a[k])==r['sha256'] and a[k].dtype.str==r['dtype'] for k,r in app['fields'].items()))
    replay,_,_,meta=apply(cfg,alt)
    checks['identical_unedited_original_saddle_block']=meta['original_block_sha256']==app['execution']['original_block_sha256'] and not meta['arithmetic_statements_modified']
    for k in OUTPUTS:checks[k+'_exact_original_replay_in_alternate_context']=np.array_equal(a[k][sl],replay[k],equal_nan=True)
    f,_,source=load_source(cfg)
    before=~f['driver_protect']&(f['u_shape']>0)&(np.isin(f['cls'],(4,5,6,11))|f['lem_extra'])
    checks['initial_source_domain_exact']=np.array_equal(before,a['initial_source_domain'])
    checks['initial_source_ownership_exact']=np.array_equal(f['saved_own'],a['initial_source_owned'])
    checks['post_saddle_domain_rule_exact']=np.array_equal((before|a['ps_rel'])&~a['ps_crest']&~a['ps_spur'],a['dom'])
    checks['every_post_saddle_movable_cell_unprotected']=not bool((a['dom']&a['prot']).any())
    checks['all_native_shore_constraints_preserved']=bool(np.all(a['zs']>=f['carrand_minimum_land_height_m']-.002))
    checks['all_fixed_values_match_original_driver_representation']=all(np.array_equal(a[k][f['fixed']],f[v][f['fixed']].astype(a[k].dtype),equal_nan=True) for k,v in SOURCE_NAMES.items())
    checks['fixed_controls_outside_actual_pass_changes']=not bool(((a['ps_rel']|a['ps_crest']|a['ps_spur']|a['ps_uzone'])&f['fixed']).any())
    rounding=np.abs(a['zs'][f['fixed']].astype(float)-f['z_start'][f['fixed']].astype(float))
    checks['no_fixed_height_error_beyond_original_float32_rounding']=bool((rounding<=np.abs(np.spacing(f['z_start'][f['fixed']].astype(np.float32))).astype(float)/2).all())
    outside=np.ones(f['cls'].shape,bool);outside[sl]=False
    for k,v in SOURCE_NAMES.items():checks[k+'_unchanged_outside_alternate_enclosure']=np.array_equal(a[k][outside],f[v][outside].astype(a[k].dtype),equal_nan=True)
    # Independently reproduce the intended drop/roughness formula from retained
    # normalized operands; do not use the moment-provider path for this check.
    relp=np.zeros((alt[1]-alt[0],alt[3]-alt[2]),np.float32)
    for key,weight in (('start12',.5),('start6',.3),('start3',.2)):
        noise=load_json(bound(cfg['noises'][key]));nb=noise['native_bbox']
        with np.load(bound(noise['payload']),allow_pickle=False) as z:
            raw=z['raw_noise'];norm=z['driver_normalized_noise']
        predicted=np.clip((raw.astype(np.float32)-np.float32(noise['driver_mean']))/noise['driver_std'],-2.5,2.5)
        checks[key+'_retained_normalization_exact']=np.array_equal(predicted,norm)
        relp+=weight*norm[alt[0]-nb[0]:alt[1]-nb[0],alt[2]-nb[2]:alt[3]-nb[2]]
    noise=load_json(bound(cfg['noises']['rim6']))
    with np.load(bound(noise['payload']),allow_pickle=False) as z:
        raw=z['raw_noise'].astype(np.float64);norm=z['driver_normalized_noise']
    checks['rim_uses_original_float64_moments']=noise['driver_moment_dtype']=='<f8' and np.array_equal(np.clip(.5+.25*(raw-noise['driver_mean'])/noise['driver_std'],0,1),norm)
    def smooth(q):
        q=np.clip(q,0.,1.);return q*q*(3.-2.*q)
    with np.load(bound(geo['payload']),allow_pickle=False) as z:
        for row in geo['records']:
            if row['metadata']['skip'] is not None:continue
            label=row['global_label'];bb=row['metadata']['bbox'];fields={k:z[v] for k,v in row['fields'].items() if isinstance(v,str)}
            loc=(slice(bb[0]-alt[0],bb[1]-alt[0]),slice(bb[2]-alt[2],bb[3]-alt[2]))
            full=(slice(bb[0]-b[0],bb[1]-b[0]),slice(bb[2]-b[2],bb[3]-b[2]))
            predicted=fields['Hc']-fields['drop']*smooth(fields['q'])
            predicted=predicted+np.minimum(replay['PASS_START_AMP_M'],replay['PASS_START_FRAC']*fields['drop'])*smooth(fields['q']/replay['PASS_TAPER_Q'])*relp[loc]
            predicted=np.minimum(predicted,fields['Hc']-replay['PASS_GRADE_MIN']*fields['gc']*1000.)
            released=fields['cx']&~fields['crest'];crest=fields['crest']
            checks[f'pass_{label}_independent_start_formula_exact']=np.array_equal(predicted,a[f'pass_{label:03d}_z0'],equal_nan=True)
            checks[f'pass_{label}_released_heights_exact']=np.array_equal(a['zs'][full][released],predicted[released].astype(np.float32))
            checks[f'pass_{label}_crest_record_height_exact']=np.array_equal(a['zs'][full][crest],fields['Hc'][crest].astype(np.float32))
    # The Euclidean radius-four structuring element provides an independent
    # construction of the component support used by the original group rule.
    yy,xx=np.mgrid[-4:5,-4:5];near=ndimage.binary_dilation(a['dom'],structure=(yy*yy+xx*xx<=16))
    labels,_=ndimage.label(near,np.ones((3,3),bool));seed=f['saved_own']&a['dom'];ids=np.unique(labels[seed])
    connected=np.isin(labels,ids);selected=connected&a['dom']
    checks['post_saddle_selection_independent_disk_replay_exact']=np.array_equal(selected,a['post_saddle_selected'])
    checks['all_affected_components_fully_enclosed']=not bool(connected[0].any() or connected[-1].any() or connected[:,0].any() or connected[:,-1].any())
    checks['one_affected_post_saddle_component']=len(ids)==1 and ids[0]>0
    checks['only_connected_released_cells_added']=np.array_equal(selected&~f['saved_own'],a['ps_rel']&selected)
    checks['no_unrelated_component_admitted']=not bool((selected&~np.isin(labels,np.unique(labels[f['saved_own']&a['dom']]))).any())
    checks['only_held_spurs_removed_from_original_selection']=np.array_equal(f['saved_own']&~selected,a['ps_spur']&f['saved_own'])
    checks['exact_movable_count_accounting']=int(selected.sum())==int(f['saved_own'].sum())+int((a['ps_rel']&selected).sum())-int((a['ps_spur']&f['saved_own']).sum())
    witness=report.parent/'CARRAND_HELD_SADDLES_VERIFIED_v2.npz'
    with witness.open('xb') as z:np.savez_compressed(z,packed_post_saddle_selection=np.packbits(selected,axis=1,bitorder='little'),native_bbox=np.asarray(b))
    doc=report.parent/'CARRAND_HELD_SADDLES_VERIFIED_v2.json'
    write_new_json(doc,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],noises=cfg['noises'],
        native_bbox=b,alternate_context_bbox=alt,counts=app['counts'],fixed_height_rounding_max_m=float(rounding.max(initial=0)),original_block_sha256=meta['original_block_sha256'],
        witness=dict(path=witness.relative_to(ROOT).as_posix(),**file_identity(witness)),
        saddle_heights_applied=True,saddle_application_verified=all(checks.values()),post_saddle_component_closure_verified=checks['all_affected_components_fully_enclosed'],
        actual_growth_ownership_verified=False,full_driver_prepared=False,terrain_grown=False,
        scope='All retained saddle arrays reloaded. Original unedited saddle statements reproduce every output in a different complete context; normalized-operand start formulas and held crest heights checked separately. Independent disk construction confirms the complete post-saddle component anchored only to original regional members. Context-only passes cannot seed unrelated erosion ownership. Source targets remain intact; original float32 working-height rounding is independently bounded. Later driver preparation, final growth ownership, fine grid, erosion and pass fits remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=doc.relative_to(ROOT).as_posix(),**file_identity(doc))))
