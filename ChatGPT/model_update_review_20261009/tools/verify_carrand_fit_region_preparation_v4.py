"""Independently check retained preparation, physical controls and ownership."""
import hashlib
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound
from carrand_small_preparation_context_v1 import context, CASTS
from carrand_small_region_context_v1 import context as source_context
from carrand_preparation_noise_contract_v1 import expected_noise_calls


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values(): bound(ref)
    first = load_json(bound(cfg['inputs']['primary'])); second = load_json(bound(cfg['inputs']['secondary']))
    for key, doc in (('primary_receipt', first), ('secondary_receipt', second)):
        receipt = load_json(bound(cfg['inputs'][key]))
        assert receipt['passed'] and doc['passed'] and receipt['accounting']['active_processes'] == 0
        assert not receipt['changed']
        manifest=load_json(bound(receipt['result']['control']));assert manifest['passed']
        record=next(r for r in manifest['regions'] if r['initial_region']==cfg['initial_region'])
        assert record['control']==cfg['inputs'][key.removesuffix('_receipt')]
    plan = load_json(bound(cfg['inputs']['plan'])); box = plan['native_bbox']
    checks = dict(both_parts_passed=first['passed'] and second['passed'],
                  correct_parts=first['part'] == 1 and second['part'] == 2,
                  same_recipe=first['adapted_source_sha256'] == second['adapted_source_sha256'],
                  same_noise_inputs=first['noises'] == second['noises'],
                  same_context_parts=first['parts'] == second['parts'] == cfg['parts'],
                  six_primary_arrays_replayed_exact=all(second['checks']['primary_replay_exact_'+k] for k in ('zs', 'u', 'km', 'dmf', 'accf', 'ceil')),
                  source_dependencies_closed=all(first['checks'].values()) and all(second['checks'].values()))
    arrays = {}
    for doc in (first, second):
        assert doc['inputs']['regional_source'] == cfg['inputs']['regional_source']
        assert doc['inputs']['plan'] == cfg['inputs']['plan']
        with np.load(bound(doc['payload']), allow_pickle=False) as f:
            assert list(f['native_bbox']) == box
            for k, ref in doc['fields'].items():
                v = f[k]
                checks['bytes_'+k] = v.dtype.str == ref['dtype'] and list(v.shape) == ref['shape'] and hashlib.sha256(memoryview(v).cast('B')).hexdigest() == ref['sha256']
                arrays[k] = v
    full, _, core, _ = context(cfg); src = {k: v[core] for k, v in full.items()}
    raw,raw_box,raw_core,_=source_context(cfg)
    checks['global_saddle_casts_exact']=all(np.array_equal(full[k],raw[k].astype(dtype),equal_nan=True) and full[k].dtype==np.dtype(dtype) for k,dtype in CASTS.items())
    checks['all_other_original_context_fields_exact']=all(np.array_equal(full[k],v,equal_nan=True) and full[k].dtype==v.dtype for k,v in raw.items() if k not in CASTS)
    checks['neutral_saddle_fields_exact']=all(full[k].dtype==np.bool_ and not full[k].any() for k in ('ps_rel','ps_crest','ps_spur','ps_uzone')) and full['ps_wapp'].dtype==np.float64 and bool((full['ps_wapp']==1).all())
    own = arrays['owned']; fixed = src['fixed'] | src['wet'] | src['island']
    finite = np.isfinite(src['carrand_minimum_land_height_m']) & own
    checks.update(ownership_exact=np.array_equal(own, src['saved_own']),
        physical_outlets_exact=np.array_equal(arrays['driver_outlets'], src['driver_outlets']),
        physical_protection_exact=np.array_equal(arrays['driver_protect'], src['driver_protect'] | src['fixed']),
        fixed_heights_exact=np.array_equal(arrays['zs'][fixed], src['z_start'][fixed]),
        preparation_reference_exact=np.array_equal(arrays['zs_fit'], src['z_start'].astype(np.float32)),
        minimum_land_heights_preserved=bool((arrays['zs'][finite] >= src['carrand_minimum_land_height_m'][finite]).all()),
        water_never_owned=not bool((own & src['wet']).any()), islands_never_owned=not bool((own & src['island']).any()),
        selected_group_clear_of_original_tile_edge=not bool(own[0].any() or own[-1].any() or own[:, 0].any() or own[:, -1].any()),
        source_ownership_count_exact=int(own.sum()) == plan['owned_cells'])
    for key in ('post_saddle_domain','ps_rel','ps_crest','ps_spur','ps_wapp','ps_uzone'):
        checks['saved_saddle_field_exact_'+key]=arrays[key].dtype==src[key].dtype and np.array_equal(arrays[key],src[key])
    checks['owned_excludes_held_crests_and_spurs']=not bool((own & (arrays['ps_crest']|arrays['ps_spur'])).any())
    checks['released_saddles_preserved_in_domain']=bool(arrays['post_saddle_domain'][arrays['ps_rel']].all())
    checks['original_noise_arithmetic_unchanged']=first['original_noise_arithmetic_unchanged'] and second['original_noise_arithmetic_unchanged']
    checks.update(expected_noise_calls(cfg,full,src,first,second))
    for key in ('saral_native_bank_active','saral_native_valley_active','saral_native_land_target_m','saral_native_inner_bank','carrand_reference_m'):
        checks['retained_'+key+'_exact']=arrays[key].dtype==src[key].dtype and np.array_equal(arrays[key],src[key],equal_nan=True)
    inner=src['saral_native_inner_bank']
    checks['all_inner_banks_protected_nonoutlets']=bool(arrays['driver_protect'][inner].all()) and not bool(arrays['driver_outlets'][inner].any())
    checks['inner_banks_excluded_from_growth']=not bool(own[inner].any())
    checks['inner_bank_target_cast_exact']=np.array_equal(arrays['zs'][inner],src['saral_native_land_target_m'][inner].astype(arrays['zs'].dtype))
    share = float((own & arrays['upl_tr']).sum()/own.sum()); steps = 300 if share >= .9 else 600
    checks = {k: bool(v) for k, v in checks.items()}
    dest = report.parent/'CARRAND_FIT_REGION_PREPARATION_VERIFIED_v4.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks=checks, inputs=cfg['inputs'], parts=cfg['parts'],
                   payloads=dict(primary=first['payload'], secondary=second['payload']), initial_region=plan['initial_region'],
                   native_bbox=box, native_shape=list(own.shape), source_cells=own.size, owned_cells=int(own.sum()),
                   movable_floor_cells=int(finite.sum()), fixed_water_cells=int(src['wet'].sum()), fixed_island_cells=int(src['island'].sum()), fixed_inner_bank_cells=int(inner.sum()),
                   upland_share=share, inherited_tile_steps=steps, inherited_upland_scale=600/steps,
                   full_driver_prepared=all(checks.values()), terrain_grown=False, whole_fits_complete=False,
                   scope='Both native preparation halves verified in a fresh process, with exact primary replay, source ownership and physical controls. Preparation only; actual fine-grid geometry, resampling, bounded growth and whole fits remain.'))
    write_new_json(report, dict(passed=all(checks.values()), control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
