"""Scope exact full-sheet seeded family noise for one active complement tile."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


NAMES=('family12','family6','family3','familyk16','familyk8','familyk4')


def main():
    stem='carrand_tile32_family_noise_v1'
    module='export_carrand_tile32_family_noise_v1'
    classification,receipt=passed('carrand_final_missing_tiles_classification_v1')
    base=read(P+'carrand_final_missing_tiles_classification_v1.json')
    prior=read(P+'carrand_fit_region_143_preparation_part_1_v2.json')
    deps=read(base['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in (module,'prepare_carrand_tile32_family_noise_v1'):
        sources[T+name+'.py']=ref(T+name+'.py')
    sources['v3_new_world/modeling/scripts/cearoi_noise_v1.py']=ref('v3_new_world/modeling/scripts/cearoi_noise_v1.py')
    deps['sources']=[sources[name] for name in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg=dict(worker_api='profile',inputs=dict(runtime_probe=base['inputs']['runtime_probe'],
         classification=classification['result']['control'],
         **{name:prior['noises'][name] for name in NAMES},
         provenance_dependencies=ref(P+stem+'_dependencies.json')),
         execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
           policy=base['execution']['policy'],prerequisites=[
               dict(stage='complete_tile_classification',receipt=receipt,
                    control=classification['result']['control'])]),
         worker_module=module,worker_source=ref(T+module+'.py'),
         algorithm_signature='carrand-tile32-full-sheet-family-noise-v1')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json'))


if __name__=='__main__':main()
