"""Make a disjoint full-native tile plan and one serial group profile."""
import argparse
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


PLAN = P + 'carrand_full_native_tile_plan_v1.json'


def build_plan():
    tiles = []
    for row, y0 in enumerate(range(0, 7572, 256)):
        y1 = min(y0+256, 7572)
        for col, x0 in enumerate(range(0, 8192, 128)):
            x1 = x0+128
            tiles.append(dict(id=f'tile_{row:02d}_{col:02d}',
                              bbox=[y0, y1, x0, x1], cells=(y1-y0)*128))
    groups = []
    for i in range(0, len(tiles), 8):
        chunk = tiles[i:i+8]
        groups.append(dict(group_number=len(groups)+1,
                           tile_ids=[row['id'] for row in chunk],
                           cells=sum(row['cells'] for row in chunk)))
    assert len(tiles) == 1920 and len(groups) == 240
    assert sum(row['cells'] for row in tiles) == 7572*8192 == 62029824
    assert sum(row['cells'] for row in groups) == 62029824
    assert all(len(group['tile_ids']) == 8 for group in groups)
    assert len({row['id'] for row in tiles}) == len(tiles)
    return dict(passed=True, native_shape=[7572,8192], tile_shape_max=[256,128],
                source_context_halo_native_cells=34,
                maximum_source_context_cells=(256+68)*(128+68),
                source_reader_cell_limit=300000,
                total_cells=62029824, tile_count=len(tiles), group_count=len(groups),
                tiles=tiles, groups=groups,
                scope='Exact arithmetic disjoint native tiling plan; group arrays and whole fitting require separate proof.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--group', type=int, required=True)
    args = parser.parse_args()
    plan = build_plan()
    try:
        prior = read(PLAN)
    except FileNotFoundError:
        save(PLAN, plan)
        prior = read(PLAN)
    assert prior == plan
    assert 1 <= args.group <= len(plan['groups'])
    pilot, pilot_receipt = passed('carrand_full_native_tile_pilot_verified_v2')
    base = read(P + 'carrand_combined_carry_seams_v1.json')
    stem = f'carrand_full_native_group_{args.group:03d}_v1'
    module = 'export_carrand_full_native_group_v1'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_full_native_rollout_v1',
                 'check_carrand_combined_carry_seams_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    inputs = dict(base['inputs'])
    inputs.update(plan=ref(PLAN), pilot_verified=pilot['result']['control'],
                  provenance_dependencies=ref(P + stem + '_dependencies.json'))
    prerequisites = [dict(stage='pilot_verified', receipt=pilot_receipt,
                          control=pilot['result']['control'])]
    if args.group > 1:
        previous, previous_receipt = passed(f'carrand_full_native_group_{args.group-1:03d}_v1')
        inputs['previous_group'] = previous['result']['control']
        prerequisites.append(dict(stage='previous_group', receipt=previous_receipt,
                                  control=previous['result']['control']))
    cfg = dict(worker_api='profile', inputs=inputs, group_number=args.group,
               execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                              policy=base['execution']['policy'], prerequisites=prerequisites),
               worker_module=module, worker_source=ref(T + module + '.py'),
               algorithm_signature='carrand-full-native-group-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', group=args.group,
               tiles=len(plan['groups'][args.group-1]['tile_ids'])))


if __name__ == '__main__':
    main()
