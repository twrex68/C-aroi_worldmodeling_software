"""Execute unchanged v48 family-roughness preparation on tile32."""
import ast
import hashlib
import sys
import textwrap
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy import ndimage

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
import carrand_source_support_v2 as CARRAND
from carrand_held_saddles_v1 import GlobalMoments


class BoundFamilyNoise:
    def __init__(self,cfg,box):
        bundle=load_json(bound(cfg['inputs']['family_noise']))
        assert bundle['passed'] and bundle['native_bbox']==box
        self.docs={}
        with np.load(bound(bundle['payload']),allow_pickle=False) as archive:
            for name in ('family12','family6','family3'):
                doc=load_json(bound(cfg['inputs'][name]))
                row=next(r for r in bundle['fields'] if r['name']==name)
                assert row['global_sha256']==doc['global_float32_sha256']
                self.docs[tuple(doc['spec']['keys'])]=(doc,archive[name].copy(),name)
        self.calls=[]

    def value_noise(self,shape,scale,*keys,octaves):
        doc,raw,name=self.docs[tuple(keys)]
        spec=doc['spec']
        assert list(shape)==doc['native_shape'] and octaves==spec['octaves']
        assert scale==max(2.,spec['scale_km']/doc['mean_step_km'])
        provider=self
        class Field:
            def __getitem__(self,sl):
                assert sl==(slice(5728,5918),slice(1954,2269))
                provider.calls.append(name)
                return GlobalMoments(raw.copy(),doc)
        return Field()


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    verified = load_json(bound(cfg['inputs']['tile_verified']))
    tile = load_json(bound(cfg['inputs']['tile_context']))
    assert verified['passed'] and tile['passed'] and verified['source_fields_exact'] == 60
    assert tile['tile_id']==32 and tile['group_id']==326
    with np.load(bound(tile['payload']), allow_pickle=False) as source:
        f = {key: source[key] for key in source.files if key != 'native_bbox'}
    box = tile['native_bbox']
    dom = f['final_domain']
    assert box==[5728,5918,1954,2269] and int(dom.sum()) == 27121
    assert not (dom & (f['upl_type'] > 0)).any()
    assert np.all(f['family'][dom]==18)
    assert not (dom & f['saral_design_fixed']).any()
    assert not (dom & f['driver_protect']).any()
    args = load_json(bound(cfg['inputs']['inherited_args']))['sheets']['lp']['driver']['args']
    def option(name):
        return args[args.index(name)+1]
    assert '--pass-saddles' in args and '--family-rough' in args
    assert int(option('--family-rough-v')) == 2
    assert '--small-cell-case' not in args
    source_text = bound(cfg['inputs']['driver']).read_text(encoding='utf-8')
    tree = ast.parse(source_text)
    first = source_text.index('    upl_tr = None; tr_report = None;')
    last = source_text.index('    sc_aff = None; sc_sig =')
    block = source_text[first:last]
    sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    nt = SGEO.sheet_geom('lp', 7572, 8192)
    h,w = dom.shape
    zeros = np.zeros((h,w), bool)
    a = SimpleNamespace(upland_mode='transient', max_steps=int(option('--max-steps')),
        dt=float(option('--dt')), upl_t=option('--upl-t'),
        region_kinds=str(bound(cfg['inputs']['region_bindings'])),
        region_kind_set=option('--region-kind-set'), fj_warp=None,
        plateau_hill_ceiling='--plateau-hill-ceiling' in args,
        family_rough=True, family_rough_v=2,
        upland_u_headroom='--upland-u-headroom' in args)
    noise=BoundFamilyNoise(cfg,box)
    env = dict(np=np, ndimage=ndimage, json=__import__('json'), Path=Path,
        CARRAND=CARRAND, nt=nt, slug='lp', table={}, a=a,
        H=h, W=w, Hf=7572, Wf=8192, y0w=box[0], y1w=box[1],
        x0w=box[2], x1w=box[3], sw=(slice(*box[:2]),slice(*box[2:])),
        step=float(np.mean(nt.mean_step_km())), fjd_cfg=None, sc_on=False,
        ps_rel=zeros.copy(), ps_crest=zeros.copy(), ps_spur=zeros.copy(),
        ps_wapp=np.ones((h,w), np.float64), ps_uzone=zeros.copy(),
        P={'cls':f['legacy_cls']}, F=SimpleNamespace(files=list(f)),
        NZ=noise, dom=dom, zs=f['z_start'].astype(np.float32),
        z_rec=f['carrand_reference_m'].astype(np.float32),
        ceil=f['ceiling'].astype(np.float64), u=f['u_shape'],
        km=f['k_mult'], dmf=f['d_mult'], accf=f['acc_crit_km2'],
        cls=f['legacy_cls'], fam=f['family'], upl=f['upl_type'],
        ugrp=f['upl_group'], umean=f['upl_mean'], upeak=f['upl_peak'],
        ltgt=f['lone_target'], pcol=f['pass_col'],
        carrand_feature_shift=f['carrand_feature_shift_m'])
    nodes=[]
    for node in tree.body:
        if isinstance(node,ast.Assign) and 252 <= node.lineno < 400 and all(
            isinstance(x,ast.Name) and x.id.isupper()
            for target in node.targets
            for x in ([target] if isinstance(target,ast.Name) else
                      (target.elts if isinstance(target,ast.Tuple) else []))):
            if not any(isinstance(x,(ast.Call,ast.Attribute,ast.Subscript))
                       for x in ast.walk(node.value)):
                nodes.append(node)
        if isinstance(node,ast.FunctionDef) and node.name in (
            'parse_region_kind_set','region_kinds_setup','parse_hill_headroom_set'):
            nodes.append(node)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'<original v48 setup>','exec'),env)
    env['hh_cfg']=env['parse_hill_headroom_set'](option('--hill-headroom'))
    exec(compile(textwrap.dedent(block),'<unchanged v48 pre-growth block>','exec'),env)
    before=f['z_start'].astype(np.float32)
    unit=[]
    for name in ('family12','family6','family3'):
        doc,raw,_=next(x for x in noise.docs.values() if x[2]==name)
        unit.append(np.clip((raw-np.float32(doc['driver_mean']))/
                            max(float(doc['driver_std']),1e-9),-2.5,2.5))
    relief=0.5*unit[0]+0.3*unit[1]+0.2*unit[2]
    independent=before.copy();independent[dom]=independent[dom]+30.0*relief[dom]
    checks=dict(original_block_unmodified=True,
        exactly_three_original_noise_calls=noise.calls==['family12','family6','family3'],
        independent_family18_start_formula_exact=np.array_equal(env['zs'],independent),
        start_changes_only_on_family18=np.array_equal(env['zs'][~dom],before[~dom]) and bool(np.any(env['zs'][dom]!=before[dom])),
        exact_u=np.array_equal(env['u'], f['u_shape']),
        exact_k=np.array_equal(env['km'], f['k_mult']),
        exact_d=np.array_equal(env['dmf'], f['d_mult']),
        exact_acc=np.array_equal(env['accf'], f['acc_crit_km2']),
        exact_ceiling=np.array_equal(env['ceil'], f['ceiling'].astype(np.float64)),
        no_transient_upland=env['tr_report'] is None,
        family18_roughness_applied=env['fam_rough_rep'].get(18,{}).get('px')==27121,
        no_upland_headroom=env['uhr_rep']['px']==0)
    assert all(checks.values()),checks
    payload=report.parent/'CARRAND_TILE32_PRE_GROWTH_v1.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream, native_bbox=np.array(box,np.int32),
                            final_domain=dom, z_start=env['zs'], u_shape=env['u'],
                            k_mult=env['km'], d_mult=env['dmf'],
                            acc_crit_km2=env['accf'], ceiling=env['ceil'])
    control=report.parent/'CARRAND_TILE32_PRE_GROWTH_v1.json'
    write_new_json(control,dict(passed=True,checks=checks,inputs=cfg['inputs'],
                                native_bbox=box,group_id=326,noise_calls=noise.calls,
                                original_block_sha256=hashlib.sha256(block.encode()).hexdigest(),
                                original_block_executed=True,
                                payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
                                raw_growth_complete=False,
                                scope='Exact original v48 pre-growth block on one complete group; no erosion or fit.'))
    write_new_json(report,dict(passed=True,
                               control=dict(path=control.relative_to(ROOT).as_posix(),
                                            **file_identity(control))))
