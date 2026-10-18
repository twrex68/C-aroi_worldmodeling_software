"""Execute unchanged v48 transient-island preparation on a complete owner."""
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
    ti=int(cfg['selection']['tile_id'])
    assert tile['tile_id']==ti and tile['group_ids']==cfg['selection']['group_ids']
    with np.load(bound(tile['payload']), allow_pickle=False) as source:
        f = {key: source[key] for key in source.files if key != 'native_bbox'}
    box = tile['native_bbox']
    dom = f['final_domain']
    assert box==tile['native_bbox'] and int(dom.sum()) == tile['counts']['final_domain']
    assert np.all(f['upl_type'][dom]==3)
    codes=np.unique(f['upl_group'][dom])
    assert len(codes)==1
    upland_group_code=int(codes[0]);count=int(dom.sum())
    assert not (dom & np.isin(f['family'], (3, 5, 18))).any()
    assert not (dom & f['saral_design_fixed']).any()
    assert not (dom & f['driver_protect']).any()
    groups=load_json(bound(cfg['inputs']['global_groups']))
    group=next(r for r in groups['groups'] if r['group']==upland_group_code)
    gb=group['bbox']
    assert group['upl_type']==3 and group['cells']==count
    assert gb[0]>=box[0] and gb[1]<=box[1] and gb[2]>=box[2] and gb[3]<=box[3]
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
    before=f['z_start'].astype(np.float32)
    gmax=float(f['u_shape'][dom].max())
    target=CARRAND.island_pre_target(f['upl_peak'][dom],env['UPL_ISL_PRE'],f['carrand_feature_shift_m'][dom])
    independent_z=before.copy()
    independent_z[dom]=np.maximum(before[dom],before[dom]+
        np.maximum(target-before[dom],0.0)*(f['u_shape'][dom]/max(gmax,1e-6))).astype(np.float32)
    T_my=dict(env['UPL_T_MYR'])
    for item in [q for q in option('--upl-t').split(',') if q]:
        phase_code,value=item.split(':');T_my[int(phase_code)]=float(value)
    factor=np.float32(T_my[3]/(int(option('--max-steps'))*float(option('--dt'))/1e6))
    independent_k=np.where(dom,f['k_mult'].astype(np.float32)*factor,f['k_mult']).astype(np.float32)
    independent_d=np.where(dom,f['d_mult'].astype(np.float32)*factor,f['d_mult']).astype(np.float32)
    independent_u=np.where(dom,f['u_shape'].astype(np.float32)*env['UPL_U_FRAC']*factor,
                           f['u_shape']).astype(np.float32)
    independent_ceiling=np.where(dom & np.isfinite(f['ceiling']),
        np.maximum(f['ceiling'].astype(np.float64),independent_z+1.0),f['ceiling'])
    checks=dict(original_block_unmodified=True, no_noise_or_donor_call=True,
        whole_island_group_present=True,
        exact_island_start_formula=np.array_equal(env['zs'],independent_z),
        exact_type3_clock_and_uplift=np.array_equal(env['u'],independent_u),
        exact_type3_k_clock=np.array_equal(env['km'],independent_k),
        exact_type3_diffusion_clock=np.array_equal(env['dmf'],independent_d),
        exact_acc=np.array_equal(env['accf'], f['acc_crit_km2']),
        exact_transient_ceiling=np.array_equal(env['ceil'],independent_ceiling),
        transient_island_reported=env['tr_report']['island']['px']==count,
        no_family_roughness=not env['fam_rough_rep'],
        no_upland_headroom=env['uhr_rep']['px']==0)
    assert all(checks.values()),checks
    # Original v48's SARAL.restore follows this block and zeroes run uplift
    # outside its final growth domain. No fixed cell occurs in this buffer.
    env['u']=np.where(dom,env['u'],0)
    payload=report.parent/f'CARRAND_TYPE3_OWNER_{ti:04d}_PRE_GROWTH_v2.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream, native_bbox=np.array(box,np.int32),
                            final_domain=dom, z_start=env['zs'], u_shape=env['u'],
                            k_mult=env['km'], d_mult=env['dmf'],
                            acc_crit_km2=env['accf'], ceiling=env['ceil'])
    control=report.parent/f'CARRAND_TYPE3_OWNER_{ti:04d}_PRE_GROWTH_v2.json'
    write_new_json(control,dict(passed=True,checks=checks,inputs=cfg['inputs'],
                                native_bbox=box,tile_id=ti,group_ids=tile['group_ids'],upland_group=upland_group_code,
                                original_block_sha256=hashlib.sha256(block.encode()).hexdigest(),
                                original_block_executed=True,
                                payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
                                raw_growth_complete=False,
                                scope='Exact original v48 pre-growth block on one complete group; no erosion or fit.'))
    write_new_json(report,dict(passed=True,
                               control=dict(path=control.relative_to(ROOT).as_posix(),
                                            **file_identity(control))))

