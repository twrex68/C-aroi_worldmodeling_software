"""Replay the established independent source equations on added texture regions."""
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy

cfg = read(P+'carrand_texture_source_plans_verified_v1.json')
r, rr = passed('carrand_texture_source_plans_verified_v1')
cfg['inputs']['plan_verification'] = r['result']['control']
cfg['execution']['prerequisites'].append(dict(stage='texture_source_plans_verified', receipt=rr, control=r['result']['control']))
cfg['inputs']['all_plans'] = cfg['inputs']['plan']
cfg['inputs']['background_profile'] = ref(P+'carrand_northern_background_part_1_v1.json')
cfg['parts'] = []
for part in read(cfg['inputs']['all_plans']['path'])['parts']:
    r, rr = passed('carrand_texture_region_source_part_%02d_v1'%part['part'])
    cfg['parts'].append(dict(receipt=rr, control=r['result']['control']))
module = 'verify_carrand_remaining_numeric_sources_v1'
cfg['worker_module'] = module; cfg['worker_source'] = ref(T+module+'.py')
cfg['region_worker'] = ref(T+'verify_carrand_fit_region_source_v5.py')
cfg['algorithm_signature'] = 'carrand-texture-numeric-source-v1|'+cfg['worker_source']['sha256']
assert not (ROOT/E/'carrand_continuation_chain_v2/RELEASE_texture_admission_v1.json').exists()
deps = read(cfg['inputs']['provenance_dependencies']['path']); sources = {r['path']: r for r in deps['sources']}
for name in (module+'.py', 'verify_carrand_fit_region_source_v5.py', 'prepare_carrand_texture_numeric_v1.py',
             'carrand_native_land_priority_v2.py', 'carrand_native_land_priority_v1.py'):
    sources[T+name] = ref(T+name)
deps['sources'] = [sources[k] for k in sorted(sources)]
stem = 'carrand_texture_numeric_sources_verified_v1'
save(P+stem+'_dependencies.json', deps); cfg['inputs']['provenance_dependencies'] = ref(P+stem+'_dependencies.json')
validate_policy(cfg); save(P+stem+'.json', cfg); print(E+stem+'.json')
