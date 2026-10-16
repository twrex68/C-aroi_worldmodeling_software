"""Original native return for one complete large journal or an explicit diagnostic.

Diagnostic checkpoints can qualify the numerical interface, but cannot be
published as complete regional terrain or admitted to assembly.
"""
import json
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_native_return_v1 import original_return
from carrand_fit_region_native_source_v2 import source_fields
from inspect_carrand_driver_preparation_v3 import assemble
from world_model.checkpoint import CheckpointStore
import saral_driver_controls_v2 as SARAL


def reference(path):
    return dict(path=path.relative_to(ROOT).as_posix(), **file_identity(path))


def worker(report, profile):
    cfg = load_json(profile)
    for value in cfg['inputs'].values():
        bound(value)
    region = cfg['initial_region']
    assert region in (4, 12, 121, 143)
    growth = load_json(bound(cfg['inputs']['growth']))
    receipt = load_json(bound(cfg['inputs']['growth_receipt']))
    prep = load_json(bound(cfg['inputs']['preparation']))
    assert receipt['passed'] and receipt['accounting']['active_processes'] == 0 and not receipt['changed']
    assert receipt['result']['control'] == cfg['inputs']['growth']
    assert growth['passed'] and growth['full_growth_step_verified'] and all(growth['checks'].values())
    assert prep['passed'] and prep['full_driver_prepared']
    done, total = growth['completed_steps'], growth['inherited_total_steps']
    assert total == prep['inherited_tile_steps'] and total in (300, 600)
    assert cfg['purpose'] in ('terminal_return', 'checkpoint_return_qualification')
    terminal = cfg['purpose'] == 'terminal_return'
    if terminal:
        assert done == total and growth['raw_growth_complete'], 'Terminal schedule required before array access'
    else:
        assert 0 < done < total and not growth['raw_growth_complete']
    assert growth['inputs']['driver'] == cfg['inputs']['driver']
    source_key = 'source' if region == 4 else 'regional_source'
    growth_source = growth['inputs'].get('regional_source', growth['inputs'].get('source'))
    assert growth_source == cfg['inputs']['regional_source']
    assert prep['inputs'][source_key] == cfg['inputs']['regional_source']
    if region != 4:
        assert growth['initial_region'] == prep['initial_region'] == region
        if 'preparation' in growth['inputs']:
            assert growth['inputs']['preparation'] == cfg['inputs']['preparation']
        else:
            assert region == 12
            growth_profile = load_json(bound(cfg['inputs']['growth_profile']))
            assert any(r['stage'] == 'driver_preparation' and r['control'] == cfg['inputs']['preparation']
                for r in growth_profile['execution']['prerequisites'])
    fine = load_json(bound(growth['inputs']['fine_grid']))
    assert fine['passed'] and fine['full_resampling_verified']
    cp = bound(growth['commit'])
    blob = bound(growth['checkpoint'])
    journal = CheckpointStore(cp.parent, growth['journal_signature'], max_blob_bytes=126*1048576, max_entries=256)
    commits = journal.recover()
    assert len(commits) == 2 and cp.name == 'commit-000002.json'
    assert commits[-1]['state']['done'] == done and cp.parent/commits[-1]['blob']['path'] == blob
    assert file_identity(blob) == {k:commits[-1]['blob'][k] for k in ('bytes', 'sha256')}
    with np.load(blob, allow_pickle=False) as f:
        state = f['z64']
        assert state.dtype == np.float64 and int(f['done']) == done and int(f['stopped']) == -1
        assert len(f['hist']) == len(json.loads(str(f['records']))) == done
        assert str(f['sig']) == growth['journal_signature'] and np.isfinite(state).all()
    with np.load(bound(prep['payloads']['primary']), allow_pickle=False) as f:
        start = f['zs']
    with np.load(bound(prep['payloads']['secondary']), allow_pickle=False) as f:
        own, protected, outlets = f['owned'], f['driver_protect'], f['driver_outlets']
    bank_schema = 'northern_tiled_fixed_controls' if region == 4 else 'explicit_inner_bank_fields'
    absence_tiles = 0
    if region == 4:
        raw = assemble(load_json(bound(cfg['inputs']['regional_source'])))
        src = {k:raw[k] for k in ('z_start', 'wet', 'island', 'carrand_minimum_land_height_m')}
        src['banks'] = raw['fixed'] & ~raw['wet'] & ~raw['island']
        src['bank_targets'] = raw['z_start']
        assert np.array_equal(own, raw['saved_own'])
        del raw
    else:
        source_doc = load_json(bound(cfg['inputs']['regional_source']))
        with np.load(bound(source_doc['payload']), allow_pickle=False) as archive:
            present = [k in archive.files for k in ('saral_native_inner_bank', 'saral_native_land_target_m')]
        assert present[0] == present[1], 'Partial bank schema is invalid'
        if present[0]:
            src = source_fields(cfg, prep, ('z_start', 'wet', 'island', 'saral_native_inner_bank',
                'saral_native_land_target_m', 'carrand_minimum_land_height_m'))
            src['banks'] = src.pop('saral_native_inner_bank')
            src['bank_targets'] = src.pop('saral_native_land_target_m')
        else:
            assert region in (12, 143) and source_doc['passed'] and all(source_doc['checks'].values())
            assert source_doc['checks']['complete_source_buffer_covered'] and source_doc['checks']['all_scheduled_tiles_once']
            tiles = source_doc['source_tiles']
            assert tiles and all(source_doc['checks'][r['id']+'_no_unintegrated_land_controls'] for r in tiles)
            src = source_fields(cfg, prep, ('z_start', 'wet', 'island', 'fixed', 'carrand_minimum_land_height_m'))
            assert np.array_equal(src.pop('fixed'), src['wet'] | src['island'])
            src['banks'] = np.zeros_like(src['wet'])
            src['bank_targets'] = src['z_start']
            bank_schema = 'legacy_absence_proven_by_every_physical_source_tile'
            absence_tiles = len(tiles)
    fixed = src['wet'] | src['island'] | src['banks']
    targets = src['z_start'].astype(np.float32)
    assert not (own & (fixed | protected)).any() and np.array_equal(start[fixed], targets[fixed])
    filtered, operator = original_return(state, cfg['inputs']['driver'], tuple(prep['native_shape']))
    if 'return_operator' in growth:
        assert operator == growth['return_operator']
    del state
    restored = SARAL.restore(filtered, dict(fixed=fixed, wet=src['wet'], target=targets))
    result = start.copy()
    result[own] = restored[own]
    constrained = own & np.isfinite(src['carrand_minimum_land_height_m'])
    margin = result[constrained].astype(np.float64)-src['carrand_minimum_land_height_m'][constrained]
    b = prep['native_bbox']
    y, x = np.nonzero(own)
    ids = (y+b[0])*8192+x+b[2]
    member = load_json(bound(cfg['inputs']['prepared_membership']))
    with np.load(bound(member['native_membership']), allow_pickle=False) as f:
        wanted = f['native_index'][f['initial_growth_region'] == region]
    checks = dict(exact_original_native_return=True,
        complete_checkpoint_history=True, purpose_matches_schedule=(done == total) == terminal,
        native_shape_exact=result.shape == own.shape == tuple(prep['native_shape']),
        original_float32_arrays=filtered.dtype == restored.dtype == result.dtype == np.float32,
        all_values_finite=bool(np.isfinite(result).all() and np.isfinite(filtered).all()),
        original_ownership_count=len(ids) == prep['owned_cells'], no_protected_cell_owned=not bool((own & protected).any()),
        original_fit_membership=np.array_equal(np.intersect1d(ids, wanted, assume_unique=True), wanted),
        only_original_owners_changed=np.array_equal(result[~own], start[~own]),
        owned_heights_original_return=np.array_equal(result[own], filtered[own]),
        fixed_water_islands_banks_unchanged=np.array_equal(result[fixed], targets[fixed]),
        dry_banks_protected_nonoutlets=bool(protected[src['banks']].all()) and not bool(outlets[src['banks']].any()),
        approved_bank_heights_exact=np.array_equal(result[src['banks']], src['bank_targets'][src['banks']].astype(np.float32)),
        all_present_shore_floors_retained=bool((margin >= 0).all()))
    payload = report.parent/'CARRAND_LARGE_NATIVE_RETURN_v1.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream, filtered_native_m=filtered, tile_native_m=restored, assembled_native_m=result,
            packed_owned=np.packbits(own, axis=1, bitorder='little'), native_owned_index=ids,
            native_bbox=np.asarray(b), native_floor_index=np.flatnonzero(constrained),
            native_floor_m=src['carrand_minimum_land_height_m'][constrained])
    assert payload.stat().st_size < 220*1048576
    control = report.parent/'CARRAND_LARGE_NATIVE_RETURN_v1.json'
    record = dict(passed=all(checks.values()), checks=checks, initial_region=region, purpose=cfg['purpose'],
        inputs=dict(growth=cfg['inputs']['growth'], growth_receipt=cfg['inputs']['growth_receipt'],
            preparation=cfg['inputs']['preparation'], source=cfg['inputs']['regional_source'],
            final_checkpoint=growth['checkpoint'], final_commit=growth['commit'], driver=cfg['inputs']['driver']),
        payload=reference(payload), native_bbox=b, native_shape=list(own.shape), native_owned_cells=len(ids), native_fit_cells=len(wanted),
        native_floor_cells=int(constrained.sum()), minimum_native_floor_margin_m=float(margin.min()) if margin.size else None,
        fixed_water_cells=int(src['wet'].sum()), fixed_island_cells=int(src['island'].sum()), fixed_inner_bank_cells=int(src['banks'].sum()),
        filtered_fixed_cells_changed=int(np.count_nonzero(filtered[fixed] != targets[fixed])), original_return_operator=operator,
        bank_source_schema=bank_schema, bank_absence_physical_source_tiles=absence_tiles,
        completed_steps=done, inherited_total_steps=total, raw_native_return_complete=terminal and all(checks.values()),
        checkpoint_native_return_qualified=all(checks.values()), whole_fits_complete=False,
        scope='Original complete-tile native return with fixed-control restoration and ownership-only assembly. Qualification-mode output is an incomplete-checkpoint diagnostic and is inadmissible as completed terrain.')
    write_new_json(control, record)
    dest = report.parent/'CARRAND_LARGE_NATIVE_RETURN_BATCH_v1.json'
    write_new_json(dest, dict(passed=record['passed'], checks=checks, inputs=cfg['inputs'], purpose=cfg['purpose'],
        regions=[dict(initial_region=region, passed=record['passed'], control=reference(control), payload=reference(payload),
            native_owned_cells=len(ids), native_fit_cells=len(wanted), native_floor_cells=int(constrained.sum()))],
        native_owned_cells=len(ids), native_fit_cells=len(wanted), raw_native_return_complete=record['raw_native_return_complete'],
        whole_native_assembly_complete=False, whole_fits_complete=False, terrain_complete=False))
    write_new_json(report, dict(passed=record['passed'], control=reference(dest)))
