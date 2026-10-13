"""Original registered geometry for Region 121's verified native tile."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, save, passed
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    prep, pr = passed('carrand_fit_region_121_preparation_verified_v1')
    cfg = read(P+'carrand_fit_region_143_geometry_v1.json')
    cfg['inputs']['preparation'] = prep['result']['control']
    cfg['execution'] = read(P+'carrand_fit_region_121_preparation_verified_v1.json')['execution']
    cfg['execution']['prerequisites'].append(dict(stage='actual_region_preparation', receipt=pr, control=prep['result']['control']))
    deps = read(cfg['inputs']['provenance_dependencies']['path'])
    sources = {r['path']: r for r in deps['sources']}
    sources[T+'prepare_carrand_region121_geometry_v1.py'] = ref(T+'prepare_carrand_region121_geometry_v1.py')
    deps['sources'] = [sources[k] for k in sorted(sources)]
    stem = 'carrand_fit_region_121_geometry_v1'
    save(P+stem+'_dependencies.json', deps); cfg['inputs']['provenance_dependencies'] = ref(P+stem+'_dependencies.json')
    validate_policy(cfg); save(P+stem+'.json', cfg)
    print(E+stem+'.json')


if __name__ == '__main__':
    main()
