"""Execute unchanged v48 pre-growth statements for a proven inert-input tile."""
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


class NoiseTrap:
    def value_noise(self, *args, **kwargs):
        raise AssertionError('Unexpected original noise call on inactive tile')


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    verified = load_json(bound(cfg['inputs']['tile_verified']))
    tile = load_json(bound(cfg['inputs']['tile_context']))
    assert verified['passed'] and tile['passed'] and verified['source_fields_exact'] == 60
    with np.load(bound(tile['payload']), allow_pickle=False) as source:
        f = {key: source[key] for key in source.files if key != 'native_bbox'}
    box = tile['native_bbox']
    dom = f['final_domain']
    assert int(dom.sum()) == 4941
    assert not (dom & (f['upl_type'] > 0)).any()
    assert not (dom & np.isin(f['family'], (3, 5, 18))).any()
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
    env = dict(np=np, ndimage=ndimage, json=__import__('json'), Path=Path,
        CARRAND=CARRAND, nt=nt, slug='lp', table={}, a=a,
        H=h, W=w, Hf=7572, Wf=8192, y0w=box[0], y1w=box[1],
        x0w=box[2], x1w=box[3], sw=(slice(*box[:2]),slice(*box[2:])),
        step=float(np.mean(nt.mean_step_km())), fjd_cfg=None, sc_on=False,
        ps_rel=zeros.copy(), ps_crest=zeros.copy(), ps_spur=zeros.copy(),
        ps_wapp=np.ones((h,w), np.float64), ps_uzone=zeros.copy(),
        P={'cls':f['legacy_cls']}, F=SimpleNamespace(files=list(f)),
        NZ=NoiseTrap(), dom=dom, zs=f['z_start'].astype(np.float32),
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
    checks=dict(original_block_unmodified=True, no_noise_or_donor_call=True,
        exact_start_float32=np.array_equal(env['zs'], f['z_start'].astype(np.float32)),
        exact_u=np.array_equal(env['u'], f['u_shape']),
        exact_k=np.array_equal(env['km'], f['k_mult']),
        exact_d=np.array_equal(env['dmf'], f['d_mult']),
        exact_acc=np.array_equal(env['accf'], f['acc_crit_km2']),
        exact_ceiling=np.array_equal(env['ceil'], f['ceiling'].astype(np.float64)),
        no_transient_upland=env['tr_report'] is None,
        no_family_roughness=not env['fam_rough_rep'],
        no_upland_headroom=env['uhr_rep']['px']==0)
    assert all(checks.values()),checks
    payload=report.parent/'CARRAND_FINAL_TILE106_PRE_GROWTH_v1.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream, native_bbox=np.array(box,np.int32),
                            final_domain=dom, z_start=env['zs'], u_shape=env['u'],
                            k_mult=env['km'], d_mult=env['dmf'],
                            acc_crit_km2=env['accf'], ceiling=env['ceil'])
    control=report.parent/'CARRAND_FINAL_TILE106_PRE_GROWTH_v1.json'
    write_new_json(control,dict(passed=True,checks=checks,inputs=cfg['inputs'],
                                native_bbox=box,group_id=258,
                                original_block_sha256=hashlib.sha256(block.encode()).hexdigest(),
                                original_block_executed=True,
                                payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
                                raw_growth_complete=False,
                                scope='Exact original v48 pre-growth block on one complete group; no erosion or fit.'))
    write_new_json(report,dict(passed=True,
                               control=dict(path=control.relative_to(ROOT).as_posix(),
                                            **file_identity(control))))
