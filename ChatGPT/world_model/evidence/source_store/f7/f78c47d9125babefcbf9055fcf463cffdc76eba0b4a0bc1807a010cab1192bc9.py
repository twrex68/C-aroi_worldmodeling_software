"""Bind complete native land controls and exact held passes into context jobs."""
import argparse
import copy
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, save, passed
from launch_carrand_scoped_worker_v5 import bound, validate_policy

NEW_SOURCES = ('prepare_carrand_region121_context_v1.py', 'carrand_native_land_priority_v2.py',
    'export_carrand_preparation_context_v4.py', 'carrand_fit_region_land_context_v1.py',
    'carrand_fit_region_context_reader_v3.py', 'verify_carrand_context_land_v1.py',
    'verify_carrand_fit_region_context_v3.py')


def main(stage):
    base = read(P+'carrand_region121_source_extension_part_v2.json')
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {r['path']: r for r in deps['sources']}
    for name in NEW_SOURCES:
        sources[T+name] = ref(T+name)
    deps['sources'] = [sources[k] for k in sorted(sources)]
    for r in deps['sources']:
        bound(r)
    common = copy.deepcopy(base)
    common['inputs'].pop('land_inventory')
    common['execution']['policy'] = ref(P+'carrand_northern_execution_policy_v4.json')
    for key, stem in (('regional_source', 'carrand_region121_source_extended_v1'),
                     ('extended_source_verified', 'carrand_region121_source_extended_verified_v1'),
                     ('plan', 'carrand_fit_region_121_preparation_support_v3'),
                     ('saddle_application', 'carrand_fit_region_121_saddles_applied_v3'),
                     ('saddle_verified', 'carrand_fit_region_121_saddles_verified_v3'),
                     ('held_geometry', 'carrand_fit_region_121_saddle_geometry_v2')):
        r, rr = passed(stem); common['inputs'][key] = r['result']['control']
        common['execution']['prerequisites'].append(dict(stage=key, receipt=rr, control=r['result']['control']))
    terrain = read(common['inputs']['terrain']['path'])
    for name in ('native_bank_control', 'native_valley_control'):
        common['inputs'][name] = terrain['inputs'][name]
    plan = read(common['inputs']['plan']['path'])
    assert plan['initial_region'] == 121 and len(plan['parts']) == 6
    if stage == 'parts':
        module = 'export_carrand_preparation_context_v4'
        names = [('carrand_fit_region_121_context_part_%02d_v1' % p['part'], p['part']) for p in plan['parts']]
    else:
        module = 'verify_carrand_fit_region_context_v3'
        names = [('carrand_fit_region_121_context_verified_v1', None)]
        common['parts'] = []
        for p in plan['parts']:
            r, rr = passed('carrand_fit_region_121_context_part_%02d_v1' % p['part'])
            common['parts'].append(dict(receipt=rr, control=r['result']['control']))
    for name, part in names:
        cfg = copy.deepcopy(common)
        cfg.update(worker_module=module, worker_source=ref(T+module+'.py'), initial_region=121)
        if part is None:
            cfg.pop('part', None)
        else:
            cfg['part'] = part
        save(P+name+'_dependencies.json', deps)
        cfg['inputs']['provenance_dependencies'] = ref(P+name+'_dependencies.json')
        validate_policy(cfg); save(P+name+'.json', cfg)
    print([n for n, _ in names])


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('stage', choices=['parts', 'verify'])
    main(p.parse_args().stage)
