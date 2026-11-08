"""Independently account for every verified current-carry native tile."""
from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    plan = load_json(bound(cfg['inputs']['plan']))
    assert plan['passed'] and plan['tile_count'] == 1920 and plan['group_count'] == 240
    expected = {tile['id']: tile for tile in plan['tiles']}
    seen = set()
    total_cells = total_bytes = water = island = bank = valley = 0
    peak = 0
    rows = []
    for number, bindings in enumerate(cfg['groups'], 1):
        producer = load_json(bound(bindings['producer_receipt']))
        verifier = load_json(bound(bindings['verifier_receipt']))
        control = load_json(bound(bindings['producer_control']))
        proof = load_json(bound(bindings['verifier_control']))
        assert all(item['passed'] for item in (producer, verifier, control, proof))
        assert producer['accounting']['active_processes'] == 0
        assert verifier['accounting']['active_processes'] == 0
        assert producer['result']['control'] == bindings['producer_control']
        assert verifier['result']['control'] == bindings['verifier_control']
        assert control['group_number'] == proof['group_number'] == number
        group = plan['groups'][number-1]
        assert [tile['tile_id'] for tile in control['tiles']] == group['tile_ids']
        assert control['cells'] == proof['cells'] == group['cells']
        assert proof['all_payload_hashes_and_shapes_verified']
        group_bytes = 0
        for tile in control['tiles']:
            tile_id = tile['tile_id']
            assert tile_id not in seen and tile_id in expected
            assert tile['bbox'] == expected[tile_id]['bbox']
            assert tile['cells'] == expected[tile_id]['cells']
            path = bound(tile['payload'])
            group_bytes += path.stat().st_size
            seen.add(tile_id)
            total_cells += tile['cells']
            water += tile['counts']['water']
            island += tile['counts']['island']
            bank += tile['counts']['bank']
            valley += tile['counts']['valley']
        assert group_bytes == control['array_bytes'] == proof['array_bytes']
        total_bytes += group_bytes
        peak = max(peak, producer['accounting']['reported_peak_job_memory_bytes'])
        rows.append(dict(group_number=number, cells=group['cells'], array_bytes=group_bytes,
                         producer_control=bindings['producer_control'],
                         verifier_control=bindings['verifier_control']))
    assert len(seen) == len(expected) == 1920
    assert total_cells == plan['total_cells'] == 62029824
    dest = report.parent / 'CARRAND_FULL_NATIVE_ROLLOUT_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], groups=rows,
                              native_cells=total_cells, tiles=len(seen),
                              array_bytes=total_bytes, highest_producer_peak_bytes=peak,
                              physical_counts=dict(water=water, island=island,
                                                   bank=bank, valley=valley),
                              full_native_source_tiles_complete=True,
                              grown_raw_overlaid=False, whole_fits_complete=False,
                              terrain_complete=False,
                              scope='Every source/carry tile retained, hashed and group-verified; not grown raw, fitted terrain or hydrology.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
