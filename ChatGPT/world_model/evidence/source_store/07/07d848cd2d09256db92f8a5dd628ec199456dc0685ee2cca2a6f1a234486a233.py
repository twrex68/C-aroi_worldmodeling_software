"""Exercise both actual tile functions on every native/resampling branch."""
import ast
import json
import sys
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from verify_saral_driver_controls_v1 import driver, job, SyntheticGeometry
import saral_driver_controls_v1 as old_controls
import saral_driver_controls_v2 as new_controls


def worker(report, profile):
    cfg = load_json(profile)
    for r in cfg['inputs'].values():
        bound(r)
    old_path = bound(cfg['inputs']['old_driver']); new_path = bound(cfg['inputs']['driver'])
    old_text = old_path.read_text(encoding='utf-8'); new_text = new_path.read_text(encoding='utf-8')
    old_ast = ast.parse(old_text); new_ast = ast.parse(new_text)
    old_functions = {n.name: ast.dump(n, include_attributes=False) for n in old_ast.body if isinstance(n, ast.FunctionDef)}
    new_functions = {n.name: ast.dump(n, include_attributes=False) for n in new_ast.body if isinstance(n, ast.FunctionDef)}
    changed = [n for n in old_functions if old_functions[n] != new_functions.get(n)]
    checks = dict(only_tile_function_changed=changed == ['_tile_job'],
        full_native_preparation_block_unchanged=old_text[old_text.index('    upl_tr = None; tr_report = None;'):old_text.index('    sc_aff = None; sc_sig =')]
            == new_text[new_text.index('    upl_tr = None; tr_report = None;'):new_text.index('    sc_aff = None; sc_sig =')])
    sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_erosion_v7 as engine
    h, w = 24, 26; yy, xx = np.mgrid[:h, :w]
    z = (200+3*yy+5*np.abs(xx-13)+.1*yy*xx).astype(np.float32)
    raw = dict(z_start=z, u_shape=np.ones((h,w)), k_mult=np.ones((h,w)), d_mult=np.ones((h,w)),
        acc_crit_km2=np.ones((h,w))*8, protect=np.zeros((h,w),bool), outlets=np.zeros((h,w),bool),
        cls=np.full((h,w),11), lem_extra=np.zeros((h,w),bool))
    dry = np.zeros((h,w),bool); dry[:,0:2] = True; dry[0,:5] = True; dry[8:12,11:15] = True
    wet = np.zeros_like(dry); wet[:,20:23] = True
    control = dict(fixed=dry|wet, wet=wet, target=z)
    rows = []
    for mode_name, dy, dx, mode in (('native',1,1,'fine'),('rows_up',2,1,'fine'),('cols_down',2,1,'coarse'),('cols_up',1,2,'fine'),('rows_down',1,2,'coarse')):
        sg = SyntheticGeometry(engine,dy,dx)
        outputs = {}
        for version, path, controls in (('old',old_path,old_controls),('new',new_path,new_controls)):
            for held in (False,True):
                label = mode_name+'_'+version+('_held' if held else '_null')
                ns = driver(path,engine); ns['SARAL'] = controls
                captured = {}
                def probe(zs, geom, protect, outlets, K, D, U, acc, own, *args, **kwargs):
                    captured.update(z=zs.copy(),outlets=outlets.copy(),own=own.copy(),K=np.asarray(K).copy(),D=np.asarray(D).copy(),U=np.asarray(U).copy(),acc=np.asarray(acc).copy(),
                                    geometry={k:v.copy() for k,v in geom.items()})
                    return zs.astype(np.float32),dict(lem=dict(steps_run=0,stopped_at=None),seconds_warm_step=0.)
                ns['_grow'] = probe
                j = job(raw,sg,[0,h,0,w],report.parent/label,control if held else None,0); j['iso_mode'] = mode
                plan = ns['_iso33_plan'](j['bbox'],j['origin'],j['lat_affine'],j['J'],j['dl'],mode)
                j['iso33'] = plan if plan['axis'] else None
                meta = ns['_tile_job'](j)
                with np.load(report.parent/label/'tile_0000.npz',allow_pickle=False) as f:
                    captured['returned'] = f['z']
                captured['signature'] = meta['sig']; outputs[(version,held)] = captured
        a = outputs[('old',False)]; b = outputs[('new',False)]
        checks[mode_name+'_null_every_operand_exact'] = all(np.array_equal(a[k],b[k]) for k in ('z','outlets','own','K','D','U','acc','returned')) and all(np.array_equal(a['geometry'][k],b['geometry'][k]) for k in a['geometry'])
        a = outputs[('old',True)]; b = outputs[('new',True)]
        mh,mw = b['z'].shape
        iy = np.clip(np.rint((np.arange(mh)+.5)/(mh/h)-.5).astype(int),0,h-1)
        ix = np.clip(np.rint((np.arange(mw)+.5)/(mw/w)-.5).astype(int),0,w-1)
        dry_model = dry[np.ix_(iy,ix)]; wet_model = wet[np.ix_(iy,ix)]
        checks[mode_name+'_all_dry_controls_nonoutlets'] = not bool(b['outlets'][dry_model].any())
        checks[mode_name+'_all_wet_controls_outlets'] = bool(b['outlets'][wet_model].all())
        checks[mode_name+'_only_dry_outlet_flags_changed'] = np.array_equal(b['outlets'],a['outlets']&~dry_model)
        checks[mode_name+'_other_grow_operands_exact'] = all(np.array_equal(a[k],b[k]) for k in ('z','own','K','D','U','acc')) and all(np.array_equal(a['geometry'][k],b['geometry'][k]) for k in a['geometry'])
        checks[mode_name+'_fixed_native_targets_exact'] = np.array_equal(b['returned'][control['fixed']],z[control['fixed']])
        checks[mode_name+'_new_checkpoint_signature'] = new_controls.TAG in b['signature'] and new_controls.TAG not in a['signature']
        rows.append(dict(branch=mode_name,model_shape=[mh,mw],old_dry_outlets=int(a['outlets'][dry_model].sum()),new_dry_outlets=int(b['outlets'][dry_model].sum()),actual_erosion_steps=0))
    checks = {k:bool(v) for k,v in checks.items()}
    dest = report.parent/'SARAL_DRIVER_DRY_OUTLETS_VERIFIED_v1.json'
    payloads=[dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p)) for p in sorted(report.parent.glob('*/tile_0000.npz'))]
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],cases=rows,payloads=payloads,
        null_path_bit_exact=True if all(v for k,v in checks.items() if 'null_' in k) else False,
        scope='Actual _tile_job functions and all five branches, with a read-only growth-call probe. Original numerical inputs and native fixed restoration retained; only dry-control outlet flags and associated checkpoint signature change. No erosion or final terrain adoption.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
