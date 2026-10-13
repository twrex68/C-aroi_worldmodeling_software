"""Prepare complete Region 121 source under the current physical reader.

Stdlib only. Numerical work must use the bounded launcher while both existing
growth controllers are cooperatively held at verified checkpoint boundaries.
"""
import argparse
import copy
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save, passed
from launch_carrand_scoped_worker_v5 import bound, validate_policy


def prepare(stage, part=None):
    repair, repair_ref = passed('carrand_pocket_bed_verified_v1')
    if stage == 'plan':
        base = 'carrand_fit_region_143_source_plan_v1'
        module = 'plan_carrand_fit_region_source_v4'
        name = 'carrand_fit_region_121_source_plan_v2'
    elif stage == 'part':
        base = 'carrand_fit_region_143_source_part_01_v1'
        module = 'export_carrand_preparation_context_v3'
        assert part is not None and part > 0
        name = 'carrand_fit_region_121_source_part_%02d_v2' % part
    else:
        assert stage == 'verify'
        base = 'carrand_fit_region_143_source_verified_v1'
        module = 'verify_carrand_fit_region_source_v4'
        name = 'carrand_fit_region_121_source_verified_v2'
    cfg = copy.deepcopy(read(P + base + '.json'))
    deps = read(bound(cfg['inputs']['provenance_dependencies']).relative_to(ROOT).as_posix())
    sources = {r['path']: r for r in deps['sources']}
    for n in (module + '.py', 'carrand_saral_terrain_reader_v14.py',
              'launch_carrand_scoped_worker_v5.py', 'prepare_carrand_region121_source_v2.py', 'carrand_native_land_priority_v1.py'):
        sources[T + n] = ref(T + n)
    deps['sources'] = [sources[k] for k in sorted(sources)]
    cfg.update(worker_module=module, worker_source=ref(T + module + '.py'))
    cfg['inputs'].update(terrain=ref(P + 'carrand_saral_terrain_v17.json'),
                         pocket_verification=repair['result']['control'])
    # Do not inherit Region 143 prerequisites or parts into Region 121.
    execution = copy.deepcopy(read(P + 'carrand_postgrowth_groups_v1.json')['execution'])
    execution['policy'] = ref(P + 'carrand_northern_execution_policy_v4.json')
    execution['prerequisites'].append(dict(stage='pocket_repair', receipt=repair_ref,
                                           control=repair['result']['control']))
    if stage == 'plan':
        cfg['initial_region'] = 121
    else:
        receipt, receipt_ref = passed('carrand_fit_region_121_source_plan_v2')
        plan = read(receipt['result']['control']['path'])
        assert plan['passed'] and plan['initial_region'] == 121
        cfg['inputs']['plan'] = receipt['result']['control']
        execution['prerequisites'].append(dict(stage='regional_source_plan',
            receipt=receipt_ref, control=receipt['result']['control']))
        if stage == 'part':
            assert any(p['part'] == part for p in plan['parts'])
            cfg['part'] = part
        else:
            cfg['parts'] = []
            for p in plan['parts']:
                r, rr = passed('carrand_fit_region_121_source_part_%02d_v2' % p['part'])
                cfg['parts'].append(dict(receipt=rr, control=r['result']['control']))
    for key,stem in (('land_inventory','carrand_region121_land_controls_v1'),('land_carry_proof','carrand_region121_land_carry_v1')):
        r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
        execution['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
    cfg['execution'] = execution
    for r in sources.values():
        bound(r)
    save(P + name + '_dependencies.json', deps)
    cfg['inputs']['provenance_dependencies'] = ref(P + name + '_dependencies.json')
    validate_policy(cfg)
    save(P + name + '.json', cfg)
    return E + name + '.json'


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['plan', 'part', 'verify'])
    parser.add_argument('--part', type=int)
    args = parser.parse_args()
    print(prepare(args.stage, args.part))
