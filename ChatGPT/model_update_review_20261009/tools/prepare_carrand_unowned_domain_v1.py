"""Admit serial domain classification at the current acknowledged hold."""
import argparse
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy

a=argparse.ArgumentParser();a.add_argument('phase',choices=('survey','verify'));args=a.parse_args()
state=held('unowned_height_context_v1');cfg=read(P+'carrand_unowned_height_context_v1_verified.json')
deps=read(cfg['inputs']['provenance_dependencies']['path']);cfg['inputs'].pop('candidate',None)
cfg['execution']['prerequisites']=[r for r in cfg['execution']['prerequisites'] if r['stage']!='candidate']
for key,stem in (('heights','carrand_unowned_height_context_v1'),('heights_verified','carrand_unowned_height_context_v1_verified')):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
cfg['inputs']['source_plan']=ref(E+'carrand_remaining_fit_columns_plan_v1.json')
cfg['inputs']['driver']=ref('ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py')
cfg['inputs']['held_passes']=ref(E+'carrand_held_pass_support_v1.work/CARRAND_HELD_PASS_SUPPORT_v1.json')
module='survey_carrand_unowned_domain_v1';stem='carrand_unowned_domain_v1'
if args.phase=='verify':
    r,rr=passed(stem);cfg['inputs']['candidate']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='domain_candidate',receipt=rr,control=r['result']['control']))
    module='verify_carrand_unowned_domain_v1';stem+='_verified'
sources={r['path']:r for r in deps['sources']}
for name in ('survey_carrand_unowned_domain_v1','verify_carrand_unowned_domain_v1','prepare_carrand_unowned_domain_v1','export_carrand_fit_fields_v2'):
    sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps)
cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-unowned-original-domain-v1|'+cfg['inputs']['heights']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))
