"""Execute unchanged v48 transient-upland preparation with certified halo inputs."""
import ast
import hashlib
import json
import sys
import textwrap
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy import ndimage

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
import carrand_source_support_v2 as CARRAND

HALO = (3300, 3664, 4385, 4855)
CORE = (3380, 3584, 4465, 4775)


class MomentArray:
    def __init__(self, array, mean, std):
        self.array, self.global_mean, self.global_std = array, mean, std

    def astype(self, dtype):
        assert dtype == np.float32 and self.array.dtype == dtype
        return self

    def mean(self):
        return self.global_mean

    def std(self):
        return self.global_std

    def __sub__(self, other):
        return self.array - other


class NoiseField:
    def __init__(self, value):
        self.value = value

    def __getitem__(self, selection):
        assert selection == (slice(HALO[0], HALO[1]), slice(HALO[2], HALO[3]))
        return self.value


class BoundNoise:
    def __init__(self, archive, records):
        self.archive, self.records, self.calls = archive, records, []

    def value_noise(self, shape, scale, *keys, octaves):
        assert shape == (7572, 8192) and octaves == 2
        assert tuple(keys[:3]) == ('lp', 'lem_v12', 'upland_rough')
        name = 'upland' + str(keys[3])
        assert name in ('upland12', 'upland4')
        record = self.records[name]
        assert scale == max(2.0, record['spec']['scale_km']/self.step)
        self.calls.append(name)
        return NoiseField(MomentArray(self.archive[name], record['driver_mean'],
                                      record['driver_std']))


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    halo = load_json(bound(cfg['inputs']['halo_context']))
    verified = load_json(bound(cfg['inputs']['halo_verified']))
    noise = load_json(bound(cfg['inputs']['halo_noise']))
    tile = load_json(bound(cfg['inputs']['tile_context']))
    assert all(row['passed'] for row in (halo, verified, noise, tile))
    assert halo['native_bbox'] == noise['native_bbox'] == list(HALO)
    assert tile['native_bbox'] == list(CORE) and tile['tile_id'] == 28
    with np.load(bound(halo['payload']), allow_pickle=False) as archive:
        f = {key:archive[key] for key in archive.files}
    with np.load(bound(tile['payload']), allow_pickle=False) as archive:
        owner = archive['owner_mask']
    core = np.s_[CORE[0]-HALO[0]:CORE[1]-HALO[0],
                 CORE[2]-HALO[2]:CORE[3]-HALO[2]]
    assert int(owner.sum()) == 22182 and np.array_equal(f['final_domain'][core] & owner, owner)
    dom = f['final_domain']
    um = dom & (f['upl_type'] > 0)
    assert not (um & (f['pass_released'] | f['pass_crest'] |
                     f['pass_held_spur_rim'] | f['saral_fixed'])).any()
    assert set(np.unique(f['upl_type'][um])) == {2}
    step_source = bound(cfg['inputs']['driver']).read_text(encoding='utf-8')
    tree = ast.parse(step_source)
    first = step_source.index('    upl_tr = None; tr_report = None;')
    last = step_source.index('    sc_aff = None; sc_sig =')
    block = step_source[first:last]
    args = load_json(bound(cfg['inputs']['inherited_args']))['sheets']['lp']['driver']['args']

    def option(name):
        return args[args.index(name)+1]

    assert '--pass-saddles' in args and '--family-rough' in args
    assert int(option('--family-rough-v')) == 2 and '--small-cell-case' not in args
    sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    nt = SGEO.sheet_geom('lp', 7572, 8192)
    step = float(np.mean(nt.mean_step_km()))
    radius30 = int(4 * (30.0/step) + 0.5)
    radius10 = int(4 * (10.0/step) + 0.5)
    assert CORE[0]-HALO[0] == HALO[1]-CORE[1] == CORE[2]-HALO[2] == HALO[3]-CORE[3] == 80
    assert radius30 + radius10 < 80
    for code in (5, 6):
        labels, _ = ndimage.label(f['legacy_cls'] == code, np.ones((3,3), bool))
        core_ids = np.unique(labels[core][(f['legacy_cls'][core] == code) & dom[core]])
        core_ids = core_ids[core_ids > 0]
        edge_ids = np.unique(np.r_[labels[0], labels[-1], labels[:,0], labels[:,-1]])
        assert not np.intersect1d(core_ids, edge_ids).size
    with np.load(bound(noise['payload']), allow_pickle=False) as archive:
        records = {row['name']:row for row in noise['fields']}
        NZ = BoundNoise({name:archive[name] for name in records}, records)
    NZ.step = step
    h, w = dom.shape
    zeros = np.zeros((h,w), bool)
    a = SimpleNamespace(upland_mode='transient', max_steps=int(option('--max-steps')),
        dt=float(option('--dt')), upl_t=option('--upl-t'),
        region_kinds=str(bound(cfg['inputs']['region_bindings'])),
        region_kind_set=option('--region-kind-set'), fj_warp=None,
        plateau_hill_ceiling='--plateau-hill-ceiling' in args,
        family_rough=True, family_rough_v=2,
        upland_u_headroom='--upland-u-headroom' in args)
    env = dict(np=np, ndimage=ndimage, json=json, Path=Path,
        CARRAND=CARRAND, nt=nt, slug='lp', table={}, a=a,
        H=h, W=w, Hf=7572, Wf=8192, y0w=HALO[0], y1w=HALO[1],
        x0w=HALO[2], x1w=HALO[3], sw=(slice(*HALO[:2]),slice(*HALO[2:])),
        step=step, fjd_cfg=None, sc_on=False,
        ps_rel=f['pass_released'], ps_crest=f['pass_crest'],
        ps_spur=f['pass_held_spur_rim'], ps_wapp=np.ones((h,w),np.float64),
        ps_uzone=zeros.copy(), P={'cls':f['legacy_cls']},
        F=SimpleNamespace(files=list(f)), NZ=NZ, dom=dom,
        zs=f['z_start'].astype(np.float32),
        z_rec=f['carrand_reference_m'].astype(np.float32),
        ceil=f['ceiling'].astype(np.float64), u=f['u_shape'],
        km=f['k_mult'], dmf=f['d_mult'], accf=f['acc_crit_km2'],
        cls=f['legacy_cls'], fam=f['family'], upl=f['upl_type'],
        ugrp=f['upl_group'], umean=f['upl_mean'], upeak=f['upl_peak'],
        ltgt=f['lone_target'], pcol=f['pass_col'],
        carrand_feature_shift=f['carrand_feature_shift_m'])
    nodes = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and 252 <= node.lineno < 400 and all(
            isinstance(x, ast.Name) and x.id.isupper()
            for target in node.targets
            for x in ([target] if isinstance(target, ast.Name) else
                      (target.elts if isinstance(target, ast.Tuple) else []))):
            if not any(isinstance(x,(ast.Call, ast.Attribute, ast.Subscript))
                       for x in ast.walk(node.value)):
                nodes.append(node)
        if isinstance(node, ast.FunctionDef) and node.name in (
            'parse_region_kind_set','region_kinds_setup','parse_hill_headroom_set'):
            nodes.append(node)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), '<original v48 setup>', 'exec'), env)
    env['hh_cfg'] = env['parse_hill_headroom_set'](option('--hill-headroom'))
    exec(compile(textwrap.dedent(block), '<unchanged v48 pre-growth block>', 'exec'), env)
    assert NZ.calls == ['upland12','upland4']
    assert not env['fam_rough_rep'] and env['tr_report']['lone_cluster']['px'] >= 13161
    assert not (f['saral_fixed'][core]).any()
    upland_clock = env['upl_tr'][core].copy()
    assert int((upland_clock & owner).sum()) == 21692
    env['u'] = np.where(dom, env['u'], 0)
    payload = report.parent/'CARRAND_TILE28_PRE_GROWTH_v2.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream, native_bbox=np.array(CORE,np.int32),
                            final_domain=dom[core], owner_mask=owner,
                            upland_clock=upland_clock,
                            z_start=env['zs'][core], u_shape=env['u'][core],
                            k_mult=env['km'][core], d_mult=env['dmf'][core],
                            acc_crit_km2=env['accf'][core], ceiling=env['ceil'][core])
    assert payload.stat().st_size < 256*1048576
    control = report.parent/'CARRAND_TILE28_PRE_GROWTH_v2.json'
    write_new_json(control, dict(passed=True, inputs=cfg['inputs'], native_bbox=list(CORE),
                                 owned_growth_cells=int(owner.sum()),
                                 owned_upland_clock_cells=int((upland_clock & owner).sum()),
                                 original_block_sha256=hashlib.sha256(block.encode()).hexdigest(),
                                 original_block_executed=True, global_noise_calls=NZ.calls,
                                 exact_gaussian_halo_radii_px=[radius30,radius10],
                                 stamp_components_complete=True,
                                 payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
                                 raw_growth_complete=False,
                                 scope='Original v48 pre-growth block on certified halo, cropped to tile28; no erosion or fit.'))
    write_new_json(report,dict(passed=True,
                               control=dict(path=control.relative_to(ROOT).as_posix(),
                                            **file_identity(control))))

