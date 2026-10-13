from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy

cfg = read(P+'carrand_texture_numeric_sources_verified_v1.json')
cfg['inputs']['support'] = ref(E+'carrand_texture_preparation_support_v1.work/CARRAND_REMAINING_PREPARATION_SUPPORT_v1.json')
cfg['inputs']['support_attempt'] = ref(E+'carrand_texture_preparation_support_v1.json')
for key, stem in (('recovery_diagnostic', 'carrand_texture_admission_metadata_v1'),
                  ('complete_sources', 'carrand_texture_numeric_sources_verified_v1'),
                  ('membership', 'carrand_prepared_fit_membership_v2'),
                  ('prior_context_survey', 'carrand_remaining_context_survey_v1'),
                  ('saddle_application', 'carrand_fit_region_121_saddles_applied_v3'),
                  ('saddle_verified', 'carrand_fit_region_121_saddles_verified_v3')):
    r, rr = passed(stem); cfg['inputs'][key] = r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='texture_reuse_'+key, receipt=rr, control=r['result']['control']))
cfg['inputs']['shell_fault'] = ref(E+'carrand_texture_metadata_shell_fault_v1.json')
cfg['inputs']['driver'] = ref('ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py')
assert not (ROOT/E/'carrand_continuation_chain_v2/RELEASE_texture_admission_v1.json').exists()
module = 'inspect_carrand_texture_context_reuse_v1'; cfg['worker_module'] = module; cfg['worker_source'] = ref(T+module+'.py')
deps = read(cfg['inputs']['provenance_dependencies']['path']); sources = {r['path']: r for r in deps['sources']}
for name in (module+'.py', 'prepare_carrand_texture_context_reuse_v1.py'):
    sources[T+name] = ref(T+name)
sources[cfg['inputs']['driver']['path']] = cfg['inputs']['driver']
deps['sources'] = [sources[k] for k in sorted(sources)]
stem = 'carrand_texture_context_reuse_v1'
save(P+stem+'_dependencies.json', deps); cfg['inputs']['provenance_dependencies'] = ref(P+stem+'_dependencies.json')
validate_policy(cfg); save(P+stem+'.json', cfg); print(E+stem+'.json')
