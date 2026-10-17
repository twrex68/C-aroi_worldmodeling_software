"""Replay the original D47 rows-up input statements without running erosion."""
import ast
import hashlib
import sys
import saral_driver_controls_v2 as SARAL
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound
from carrand_fit_region_native_source_v2 import source_fields


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values(): bound(ref)
    prep = load_json(bound(cfg['inputs']['preparation'])); start = load_json(bound(cfg['inputs']['fine_start']))
    geo = load_json(bound(cfg['inputs']['geometry'])); rounding = load_json(bound(cfg['inputs']['return_rounding']))
    assert all(d['passed'] for d in (prep, start, geo, rounding))
    assert rounding['localized_dtype_return_verified']
    rr=next(r for r in rounding['regions'] if r['initial_region']==prep['initial_region'])
    assert rr['passed'] and all(rr['checks'].values()) and rr['start']==cfg['inputs']['fine_start']
    rounding=dict(rounding,native_floor_cells=rr['native_floor_cells'],model_floor_cells=start['model_floor_cells'],
                  minimum_actual_native_margin_m=next(r['minimum_margin_m'] for r in rr['tests'] if r['case']=='limiting'))
    assert start['inputs']['preparation'] == cfg['inputs']['preparation'] and start['inputs']['geometry'] == cfg['inputs']['geometry']
    with np.load(bound(prep['payloads']['primary']), allow_pickle=False) as f:
        source = {k: f[k] for k in ('zs', 'km', 'dmf', 'u', 'accf')}
    with np.load(bound(prep['payloads']['secondary']), allow_pickle=False) as f:
        own = f['owned']; ot = f['driver_outlets'].copy(); ulm = f['upl_tr']
    fields=source_fields(cfg,prep,('cls','wet','island','saral_native_inner_bank'))
    cls=fields['cls'];wet=fields['wet'];inner=fields['saral_native_inner_bank']
    dry_control=dict(fixed=wet|fields['island']|inner,wet=wet)
    del fields
    ot[0, :] = ot[-1, :] = ot[:, 0] = ot[:, -1] = True
    ot &= ~own | np.isin(cls, (0, 1, 2))
    ot=SARAL.keep_dry_outlets(ot,dry_control)
    assert ot.any()
    scale = prep['inherited_upland_scale']
    for k in ('km', 'dmf', 'u'):
        if scale != 1: source[k] = np.where(ulm, source[k]*scale, source[k])
    path = bound(cfg['inputs']['driver']); text = path.read_text(encoding='utf-8'); tree = ast.parse(text)
    tile = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == '_tile_job')
    branch = next(n for n in tile.body if isinstance(n, ast.If) and any(isinstance(x, ast.Name) and x.id == 'iso_mode' for x in ast.walk(n.test)))
    gi = next(i for i, n in enumerate(branch.body) if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name) and n.value.func.id == '_grow')
    grow = branch.body[gi].value
    sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_erosion_v4 as E
    box = prep['native_bbox']; Ht, Wt = own.shape; c0, cy, cx = geo['lat_affine']
    env = dict(SARAL=SARAL,job=dict(saral_controls=dry_control),np=np, Ht=Ht, Wt=Wt, fiso=geo['fiso'], own=own, ot=ot, cls_t=cls,
               zs_t=source['zs'], km_t=source['km'], dmf_t=source['dmf'], u_t=source['u'], accf_t=source['accf'],
               c0=c0, cy=cy, cx=cx, y0=0, y1=Ht, x0=0, x1=Wt, y0w=box[0], x0w=box[2],
               E5=E, J=np.array(geo['jacobian']), dlat_km=geo['ns_km'], dlon_km=geo['ew_km_equator'],
               kalp=.00125, Dd=.3, u0=.0006, acc_scale=1.)
    exec(compile(ast.Module(body=branch.body[:gi], type_ignores=[]), str(path), 'exec'), env)
    checks = dict(actual_dtype_return_proven=True, original_rows_up_shape=list(env['zs_c'].shape) == start['model_shape'])
    with np.load(bound(start['payload']), allow_pickle=False) as f:
        checks['original_start_every_cell_exact'] = np.array_equal(env['zs_c'], f['z_start'])
        checks['original_ownership_every_cell_exact'] = np.array_equal(env['own_c'], np.unpackbits(f['packed_owned'], axis=1, count=Wt, bitorder='little').astype(bool))
        checks['original_outlets_every_cell_exact'] = np.array_equal(env['ot_c'], np.unpackbits(f['packed_outlets'], axis=1, count=Wt, bitorder='little').astype(bool))
        checks['all_native_constraints_in_rounding_proof'] = len(f['native_floor_m']) == prep['movable_floor_cells'] == rounding['native_floor_cells']
        checks['all_model_constraints_in_rounding_proof'] = len(f['floor_index']) == rounding['model_floor_cells']
    for key, v in env['geom_c'].items():
        checks['original_geometry_every_byte_'+key] = hashlib.sha256(memoryview(v).cast('B')).hexdigest() == start['geometry'][key]['sha256']
    del env['geom_c'], env['g_c'], env['zs_c']
    params = {}
    for pair in cfg['parameters']:
        receipt = load_json(bound(pair['receipt'])); doc = load_json(bound(pair['control']))
        assert receipt['passed'] and doc['passed'] and receipt['accounting']['active_processes'] == 0
        assert receipt['result']['control'] == pair['batch_control'] and not receipt['changed']
        batch=load_json(bound(pair['batch_control']))
        assert batch['passed'] and all(batch['checks'].values())
        matches=[r for r in batch['regions'] if r['initial_region']==prep['initial_region']]
        assert len(matches)==1 and matches[0]['control']==pair['control'] and matches[0]['passed']
        assert batch['inputs']['fine_start_batch']==cfg['inputs']['fine_start_batch']
        assert batch['stage']==doc['field'].lower()

        assert doc['inputs']['fine_start'] == cfg['inputs']['fine_start'] and doc['inputs']['preparation'] == cfg['inputs']['preparation']
        key = doc['field']; assert key not in params
        params[key] = dict(control=pair['control'], receipt=pair['receipt'], payload=doc['payload'])
        argument = grow.args[dict(K=4, D=5, U=6, acc=7)[key]]
        expected = eval(compile(ast.Expression(body=argument), str(path), 'eval'), env)
        with np.load(bound(doc['payload']), allow_pickle=False) as f: actual = f[key]
        checks['original_parameter_every_cell_'+key] = np.array_equal(actual, expected)
        checks['saved_parameter_hash_'+key] = hashlib.sha256(memoryview(actual).cast('B')).hexdigest() == doc['fields'][key]['sha256']
        del actual, expected
    with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:
        inner=f['saral_native_inner_bank'];target=f['saral_native_land_target_m']
    Hc=start['model_shape'][0];fy=Hc/Ht;rnn=np.clip(np.rint((np.arange(Hc)+.5)/fy-.5).astype(int),0,Ht-1)
    with np.load(bound(start['payload']),allow_pickle=False) as f:
        bank=np.unpackbits(f['packed_inner_banks'],axis=1,count=Wt,bitorder='little').astype(bool)
        outs=np.unpackbits(f['packed_outlets'],axis=1,count=Wt,bitorder='little').astype(bool)
        owned=np.unpackbits(f['packed_owned'],axis=1,count=Wt,bitorder='little').astype(bool)
        checks['all_native_inner_bank_indices_exact']=np.array_equal(f['native_inner_bank_index'],np.flatnonzero(inner))
        checks['all_authoritative_inner_bank_targets_exact']=np.array_equal(f['native_inner_bank_target_m'],target[inner])
        checks['model_inner_bank_registration_exact']=np.array_equal(bank,inner[rnn])
        checks['all_model_inner_banks_held_nonoutlets']=not bool((bank&(owned|outs)).any())
        checks['all_model_inner_bank_start_heights_exact']=np.array_equal(f['z_start'][bank],target[rnn][bank].astype(np.float32))
    checks['native_inner_banks_nonoutlets']=not bool(ot[inner].any())
    checks['all_four_parameters_present'] = set(params) == {'K', 'D', 'U', 'acc'}
    checks['original_schedule_retained']=prep['inherited_tile_steps']==(300 if float((own&ulm).sum()/own.sum())>=.9 else 600)
    checks['original_upland_coefficient_scale_retained']=scale==600/prep['inherited_tile_steps']
    dest = report.parent/'CARRAND_FIT_REGION_FINE_GRID_VERIFIED_v6.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks={k: bool(v) for k, v in checks.items()}, inputs=cfg['inputs'],
                   parameters=params, start_payload=start['payload'], geometry=start['geometry'],
                   native_bbox=box, native_shape=list(own.shape), initial_region=prep['initial_region'],
                   model_shape=start['model_shape'], model_cells=start['model_cells'], model_owned_cells=start['model_owned_cells'],
                   native_inner_bank_cells=int(inner.sum()),model_inner_bank_cells=int(bank.sum()),
                   native_floor_cells=rounding['native_floor_cells'], model_floor_cells=rounding['model_floor_cells'],
                   inherited_tile_steps=prep['inherited_tile_steps'],inherited_upland_scale=scale,
                   limiting_native_float32_floor_margin_min_m=rounding['minimum_actual_native_margin_m'],
                   full_resampling_verified=all(checks.values()), terrain_grown=False, production_admitted=False, localized_return_required=start["localized_return_required"],
                   scope='Original driver AST statements and all four original _grow argument expressions replay every saved model input, ownership, outlet and geometry byte. The independently checked localized dtype-return proof binds every native constraint and retains original output outside infeasible shore sites. This is resampling acceptance, not erosion or final fitting.'))
    write_new_json(report, dict(passed=all(checks.values()), control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
