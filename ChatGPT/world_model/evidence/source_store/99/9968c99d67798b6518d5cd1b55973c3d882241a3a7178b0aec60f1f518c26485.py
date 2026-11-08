"""Run the original v48 tile worker on a certified family-rough group."""
import importlib.util
import json
import sys
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():bound(reference)
    prepared=load_json(bound(cfg['inputs']['pre_growth']))
    tile=load_json(bound(cfg['inputs']['tile_context']))
    preflight=load_json(bound(cfg['inputs']['resource_preflight']))
    assert prepared['passed'] and tile['passed'] and preflight['passed']
    box=[5728,5918,1954,2269]
    row=next(r for r in preflight['tiles'] if r['tile_id']==32)
    assert row['bbox']==box and row['branch']=='native' and row['model_cells']==59850
    with np.load(bound(prepared['payload']),allow_pickle=False) as p, \
         np.load(bound(tile['payload']),allow_pickle=False) as s:
        assert p['native_bbox'].tolist()==box==s['native_bbox'].tolist()
        own=p['final_domain'].copy()
        assert int(own.sum())==27121 and np.array_equal(own,s['final_domain'])
        fixed=s['saral_design_fixed'].astype(bool)
        wet=s['carrand_selected_water'].astype(bool)
        assert not fixed.any() and not wet.any() and not s['canyon_trunk'].any()
        arrays={key:p[key].copy() for key in ('z_start','u_shape','k_mult','d_mult','acc_crit_km2')}
        outl=s['driver_outlets'].astype(bool)
        cls=s['legacy_cls'].copy()
        target=s['z_start'].astype(np.float32)
    args=load_json(bound(cfg['inputs']['inherited_args']))['sheets']['lp']['driver']['args']
    def option(name):return args[args.index(name)+1]
    assert '--routing' not in args and '--erod-bands' not in args
    assert '--small-cell-case' not in args
    assert int(option('--max-steps'))==600
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    sys.path.insert(0,str(ROOT/'ChatGPT/model_update_review_20261009/tools'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    sg=SGEO.sheet_geom('lp',7572,8192)
    assert sg.kind=='affine'
    path=bound(cfg['inputs']['driver'])
    spec=importlib.util.spec_from_file_location('carrand_bound_v48_tile32',path)
    driver=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(driver)
    sig='carrand-tile32-certified-family-pre-growth-v1|'+prepared['original_block_sha256']
    job=dict(origin=(0,0),lat_affine=(sg.c0,sg.cy,sg.cx),J=sg.J,
             dl=(sg.dlat_km,sg.dlon_km),sg=sg,
             kalp=float(option('--kalp')),D=float(option('--D')),
             u0=float(option('--u0')),acc_scale=float(option('--acc-scale')),
             dt=float(option('--dt')),max_steps=int(option('--max-steps')),
             iso_mode=option('--iso-mode'),sig=sig,routing='d8',
             work=str(report.parent),ti=32,bbox=tuple(box),n_groups=1,
             own=own,iso33=None,zs=np.ascontiguousarray(arrays['z_start']),
             km=np.ascontiguousarray(arrays['k_mult']),
             dmf=np.ascontiguousarray(arrays['d_mult']),
             u=np.ascontiguousarray(arrays['u_shape']),
             accf=np.ascontiguousarray(arrays['acc_crit_km2']),
             outl=np.ascontiguousarray(outl),cls=np.ascontiguousarray(cls),
             no_stop=False,trunk=None,n_steps=600,upl_scale=1.0,ulm=None,
             saral_controls=dict(fixed=fixed,wet=wet,target=target))
    meta=driver._tile_job(job)
    checkpoint=report.parent/'tile_0032.npz'
    with np.load(checkpoint,allow_pickle=False) as result:
        assert result['bbox'].tolist()==box
        z=result['z'].copy()
        assert json.loads(str(result['meta']))==meta
    assert z.shape==own.shape and np.isfinite(z).all()
    assert np.array_equal(z[~own],arrays['z_start'][~own])
    assert meta['own_px']==27121 and meta['tile_px']==59850 and meta['groups']==1
    assert meta['steps'] is not None and 1<=meta['steps']<=600
    assert meta['resampled'] is False and meta['no_stop'] is False
    control=report.parent/'CARRAND_TILE32_GROWTH_PILOT_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],tile=32,group=326,
                                native_bbox=box,meta=meta,
                                checkpoint=dict(path=checkpoint.relative_to(ROOT).as_posix(),
                                                **file_identity(checkpoint)),
                                journal_path=str(checkpoint.with_name(checkpoint.stem+'_part').with_suffix('.journal').relative_to(ROOT)),
                                original_v48_tile_job_executed=True,
                                production_signature=False,
                                independent_growth_check_pending=True,
                                full_raw_complement_complete=False,
                                whole_fits_complete=False,
                                scope='One complete current-source outside-support group raw-growth pilot; no global fit or hydrology.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
