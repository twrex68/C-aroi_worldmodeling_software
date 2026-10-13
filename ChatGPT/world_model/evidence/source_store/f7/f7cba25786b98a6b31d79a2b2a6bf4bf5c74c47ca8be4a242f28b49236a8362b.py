"""Prepare eleven serial original-noise jobs for all 63 separate regions."""
import argparse
import copy
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save, passed
from prepare_carrand_region143_noise_v2 import NAMES
from launch_carrand_scoped_worker_v5 import validate_policy


def main(key):
    survey, receipt = passed('carrand_remaining_context_survey_v1')
    context = read(P+'carrand_remaining_context_survey_v1.json')
    original = read(P+'carrand_fit_region_143_noise_'+key+'_v2.json')
    previous, previous_receipt = passed('carrand_fit_region_143_noise_'+key+'_v2')
    cfg = copy.deepcopy(original)
    cfg['inputs'].pop('preparation_support', None)
    cfg['inputs'].pop('donors_verified', None)
    cfg['inputs'].update(context_schedule=context['inputs']['context_schedule'],
        context_survey=survey['result']['control'], noise_reference=previous['result']['control'],
        driver=context['inputs']['driver'])
    cfg['execution'] = copy.deepcopy(context['execution'])
    cfg['execution']['prerequisites'].append(dict(stage='remaining_context_survey', receipt=receipt, control=survey['result']['control']))
    cfg['execution']['prerequisites'].append(dict(stage='original_noise_reference', receipt=previous_receipt, control=previous['result']['control']))
    module = 'build_carrand_remaining_noise_v1'
    cfg['worker_module'] = module; cfg['worker_source'] = ref(T+module+'.py')
    deps = read(original['inputs']['provenance_dependencies']['path'])
    sources = {r['path']: r for r in deps['sources']}
    for name in (module+'.py', 'prepare_carrand_remaining_noise_v1.py'):
        sources[T+name] = ref(T+name)
    sources[cfg['inputs']['driver']['path']] = cfg['inputs']['driver']
    deps['sources'] = [sources[k] for k in sorted(sources)]
    name = 'carrand_remaining_noise_'+key+'_v1'
    save(P+name+'_dependencies.json', deps)
    cfg['inputs']['provenance_dependencies'] = ref(P+name+'_dependencies.json')
    validate_policy(cfg); save(P+name+'.json', cfg); print(E+name+'.json')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('name', choices=NAMES)
    main(parser.parse_args().name)
