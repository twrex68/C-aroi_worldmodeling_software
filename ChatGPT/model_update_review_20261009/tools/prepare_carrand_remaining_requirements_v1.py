"""Prepare one bounded read-only inventory after complete context verification."""
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save, passed
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    survey, receipt = passed('carrand_remaining_context_survey_v1')
    cfg = read(P+'carrand_remaining_context_survey_v1.json')
    cfg['inputs']['context_survey'] = survey['result']['control']
    cfg['inputs']['global_groups'] = ref(E+'carrand_global_pass_donors_v1.work/CARRAND_GLOBAL_POSTPASS_UPLAND_GROUPS_v1.json')
    cfg['execution']['prerequisites'].append(dict(stage='remaining_context_survey', receipt=receipt, control=survey['result']['control']))
    module = 'inspect_carrand_remaining_driver_requirements_v1'
    cfg['worker_module'] = module; cfg['worker_source'] = ref(T+module+'.py')
    deps = read(cfg['inputs']['provenance_dependencies']['path'])
    sources = {r['path']:r for r in deps['sources']}
    for name in (module+'.py', 'prepare_carrand_remaining_requirements_v1.py'):
        sources[T+name] = ref(T+name)
    deps['sources'] = [sources[k] for k in sorted(sources)]
    stem = 'carrand_remaining_driver_requirements_v1'
    save(P+stem+'_dependencies.json', deps)
    cfg['inputs']['provenance_dependencies'] = ref(P+stem+'_dependencies.json')
    validate_policy(cfg); save(P+stem+'.json', cfg); print(E+stem+'.json')


if __name__ == '__main__':
    main()
