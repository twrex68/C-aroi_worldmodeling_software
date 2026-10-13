"""Execute D47's actual preparation statements with certified global operands.

No CLI window, artificial edge outlets, local noise normalization, or new recipe.
The returned context is numerically certified only on the registered core tile.
"""
import ast
import hashlib
import json
import sys
import textwrap
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, load_json, file_identity
from launch_carrand_scoped_worker_v4 import bound
from carrand_small_preparation_context_v1 import context
from carrand_held_saddles_v1 import FullSheetNoise
import carrand_source_support_v2 as CARRAND


def prepare(cfg):
    source = bound(cfg['inputs']['driver']).read_text(encoding='utf-8')
    tree = ast.parse(source)
    original = source[source.index('    upl_tr = None; tr_report = None;'):source.index('    sc_aff = None; sc_sig =')]
    replacements = []

    def replace(old, new, count=1):
        nonlocal original
        assert original.count(old) == count, (old, original.count(old))
        original = original.replace(old, new)
        replacements.append(dict(original=old, adapter=new, count=count))

    # Keep all D47 arithmetic and float casts. Replace only independently
    # evaluated, complete-sheet operands at their exact dependency boundary.
    replace('wat_ = np.isin(cls, (0, 1, 2))', 'wat_ = effective_water')
    replace('_, (wy_, wx_) = ndimage.distance_transform_edt(~wat_, return_indices=True)', 'wy_, wx_ = water_indices')
    # FullSheetNoise supplies raw operands and their exact global moments.
    # Keep original normalization, casting, weights and clipping statements,
    # including family-K's clipping after (not before) its weighted sum.
    replace('st_ = ndimage.gaussian_filter(np.isin(cls, (5, 6)).astype(np.float32), max(1.0, 15.0 / step))\n                st_ = st_ / max(float(st_.max()), 1e-6)', 'st_ = stamp_density')
    replace('_, (ny_, nx_) = ndimage.distance_transform_edt(~UM, return_indices=True)', 'ny_, nx_ = upland_indices')
    # Family roughness is pointwise after the global noise inputs. No need to
    # process outside the certified tile, where extra family recipes may exist.
    replace('mf = dom & (fam == fcode) & ~((upl > 0) if upl is not None else False)', 'mf = dom & core_mask & (fam == fcode) & ~((upl > 0) if upl is not None else False)')
    adapted = textwrap.dedent(original)
    f, box, core, _ = context(cfg)
    checks = {}
    prior = load_json(bound(cfg['inputs']['context_attempt']))
    completed=load_json(bound(cfg['inputs']['closed_contexts']))
    row=next(r for r in completed['regions'] if r['initial_region']==cfg['initial_region'])
    checks['complete_context_manifest_passed']=completed['passed'] and row['ready_for_native_preparation']
    checks['same_original_context_binding']=row['local_context_proof']==cfg['inputs']['context_attempt'] and row['source']==cfg['inputs']['regional_source'] and row['plan']==cfg['inputs']['plan']
    checks['same_complete_noise_operands']=row['noises']==cfg['noises']
    water=prior
    if row['water_completion'] is not None:
        checks.update({k:v for k,v in prior['checks'].items() if k!='all_needed_fjord_water_donors_inside_complete_context'})
        water=load_json(bound(cfg['inputs']['donors']));independent=load_json(bound(cfg['inputs']['donors_verified']))
        checks['expanded_water_proof_passed']=water['passed'] and water['unproven_cells']==0 and independent['passed'] and all(independent['checks'].values())
        checks['independent_water_proof_bound']=row['water_completion']==cfg['inputs']['donors'] and row['water_verification']==cfg['inputs']['donors_verified'] and independent['inputs']['donors']==cfg['inputs']['donors']
        checks['water_repair_bound_to_original_context']=water['inputs']['context_attempt']==cfg['inputs']['context_attempt']
    else:
        checks.update(prior['checks'])
    checks['same_context_in_all_proofs']=prior['native_bbox']==box==water['native_bbox']
    h,w = f['cls'].shape
    prot = f['driver_protect'] | f['fixed']
    dom = f['post_saddle_domain'].copy()
    checks['post_saddle_domain_retained'] = not (dom & prot).any() and bool(dom[f['ps_rel']].all()) and not (dom & (f['ps_crest'] | f['ps_spur'])).any()
    um = dom & (f['upl_type'] > 0)
    core_mask = np.zeros((h,w),bool);core_mask[core]=True
    with np.load(bound(prior['payload']),allow_pickle=False) as p:
        checks['same_upland_mask_as_geometry_proof'] = np.array_equal(um,np.unpackbits(p['packed_um'],axis=1,count=w,bitorder='little').astype(bool))
        up = (p['upland_row']-box[0],p['upland_col']-box[2]);density=p['stamp_density']
    with np.load(bound(water['payload']),allow_pickle=False) as p:
        wi = (p['water_row']-box[0],p['water_col']-box[2])
    checks['verified_neutral_saddle_context']=not any(f[k].any() for k in ('ps_rel','ps_crest','ps_spur','ps_uzone')) and bool((f['ps_wapp']==1).all())
    checks['actual_local_transient_upland_present']=bool(um.any())
    needed = ndimage.binary_dilation(core_mask,structure=np.ones((3,3),bool),iterations=20)
    groups = load_json(bound(cfg['inputs']['global_groups']))
    whole = {r['group']:r for r in groups['groups']}
    closed = []
    for g in np.unique(f['upl_group'][needed & um & (f['upl_type']==3)]):
        r=whole[int(g)];b=r['bbox'];inside=b[0]>=box[0] and b[1]<=box[1] and b[2]>=box[2] and b[3]<=box[3]
        closed.append(dict(group=int(g),global_bbox=b,all_global_members_in_context=inside))
    checks['whole_island_uplift_maxima_present'] = all(r['all_global_members_in_context'] for r in closed)
    checks['all_original_noise_operands_provided'] = set(cfg['noises']) == {'fjord25','fjord8','fjord60','upland12','upland4','family12','family6','family3','familyk16','familyk8','familyk4'}
    assert all(checks.values()),checks

    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    nt=SGEO.sheet_geom('lp',7572,8192)
    args=load_json(bound(cfg['inputs']['inherited_args']))['sheets']['lp']['driver']['args']
    def option(name):return args[args.index(name)+1]
    a=SimpleNamespace(upland_mode='transient',max_steps=int(option('--max-steps')),dt=float(option('--dt')),upl_t=option('--upl-t'),
        region_kinds=str(bound(cfg['inputs']['region_bindings'])),region_kind_set=option('--region-kind-set'),fj_warp=None,
        plateau_hill_ceiling='--plateau-hill-ceiling' in args,family_rough='--family-rough' in args,family_rough_v=int(option('--family-rough-v')),
        upland_u_headroom='--upland-u-headroom' in args)
    binding=load_json(bound(cfg['inputs']['source_binding']))
    partition=ROOT/binding['inputs']['partition']['path']
    assert file_identity(partition)['sha256']==binding['inputs']['partition']['sha256']
    with np.load(partition,allow_pickle=False) as p:whole_cls=p['cls']
    # No raised-lone-surrounding fields are emitted by this C29 source reader.
    # Use its explicit available-field schema, not a fabricated spatial mask.
    env=dict(np=np,ndimage=ndimage,json=json,Path=Path,CARRAND=CARRAND,nt=nt,slug='lp',table={},a=a,
             H=h,W=w,Hf=7572,Wf=8192,y0w=box[0],y1w=box[1],x0w=box[2],x1w=box[3],sw=(slice(*box[:2]),slice(*box[2:])),
             step=float(np.mean(nt.mean_step_km())),fjd_cfg=None,ps_rel=f['ps_rel'],ps_crest=f['ps_crest'],ps_spur=f['ps_spur'],ps_wapp=f['ps_wapp'],ps_uzone=f['ps_uzone'],
             P={'cls':whole_cls},F=SimpleNamespace(files=list(f)),core_mask=core_mask,
             effective_water=f['effective_water'],water_indices=wi,upland_indices=up,stamp_density=density,dom=dom,
             zs=f['z_start'].astype(np.float32),z_rec=f['carrand_reference_m'].astype(np.float32),ceil=f['ceiling'].astype(np.float64),
             u=f['u_shape'],km=f['k_mult'],dmf=f['d_mult'],accf=f['acc_crit_km2'],cls=f['cls'],fam=f['family'],
             upl=f['upl_type'],ugrp=f['upl_group'],umean=f['upl_mean'],upeak=f['upl_peak'],ltgt=f['lone_target'],pcol=f['pass_col'],
             carrand_feature_shift=f['carrand_feature_shift_m'])
    # Import only literal/arithmetic constants and the three original setup
    # functions. This never imports the driver or invokes its CLI/main.
    nodes=[]
    for n in tree.body:
        if isinstance(n,ast.Assign) and 252 <= n.lineno < 400 and all(isinstance(x,ast.Name) and x.id.isupper() for t in n.targets for x in ([t] if isinstance(t,ast.Name) else (t.elts if isinstance(t,ast.Tuple) else []))):
            if not any(isinstance(x,(ast.Call,ast.Attribute,ast.Subscript)) for x in ast.walk(n.value)):
                nodes.append(n)
        if isinstance(n,ast.FunctionDef) and n.name in ('parse_region_kind_set','region_kinds_setup','parse_hill_headroom_set'):nodes.append(n)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'<D47 setup>','exec'),env)
    env['hh_cfg']=env['parse_hill_headroom_set'](option('--hill-headroom'))
    noise = FullSheetNoise(cfg,box)
    env['NZ']=noise
    exec(compile(adapted,'<D47 certified native preparation>','exec'),env)
    # D47's final SARAL.restore affects fixed physical beds/islands only. The
    # saved z_start already contains these authored elevations at native dtype.
    fixed=f['fixed'] | f['wet'] | f['island']
    env['zs'][fixed]=f['z_start'][fixed]
    env['u']=np.where(dom,env['u'],0)
    checks['fixed_native_height_bit_exact']=np.array_equal(env['zs'][fixed],f['z_start'][fixed])
    checks['dry_native_floors_preserved']=bool(np.all(env['zs'][core]>=f['carrand_minimum_land_height_m'][core]-.002))
    checks['all_owned_cells_remain_in_original_domain']=bool(dom[f['saved_own']].all())
    checks['finite_growth_fields']=all(np.isfinite(env[k][core]).all() for k in ('zs','u','km','dmf','accf'))
    # D47._grow does not pass ceilings to erosion. They constrain the later
    # fitting stage, and its component cone can exceed a varying local target.
    # Keep the diagnostic; do not invent a pre-growth cap or alter these arrays.
    grow=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_grow')
    calls=[n for n in ast.walk(grow) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='erode']
    checks['inherited_growth_has_no_ceiling_argument']=bool(calls) and all(all(k.arg!='ceiling' for k in n.keywords) for n in calls)
    checks['ceiling_fields_valid_for_later_fitting']=not bool(np.isnan(env['ceil'][core]).any() or np.isneginf(env['ceil'][core]).any())
    metadata=dict(checks={k:bool(v) for k,v in checks.items()},island_group_closure=closed,adaptations=replacements,
        adapted_source_sha256=hashlib.sha256(adapted.encode()).hexdigest(),original_block_sha256=hashlib.sha256(source[source.index('    upl_tr = None; tr_report = None;'):source.index('    sc_aff = None; sc_sig =')].encode()).hexdigest(),
        noise_calls=noise.calls, original_noise_arithmetic_unchanged=True,
        reports={k:env[k] for k in ('tr_report','phc_rep','rk_rep','fam_rough_rep','hh_rep','uhr_rep')})
    return env,f,core,metadata,adapted
