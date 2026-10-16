"""Admit complete source-region dependency mapping for active unowned context."""
import argparse
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy

ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('map','verify'));a=ap.parse_args();state=held('uncovered_postsaddle_v1')
cfg=read(P+'carrand_uncovered_postsaddle_v1_verified.json');deps=read(cfg['inputs']['provenance_dependencies']['path']);cfg['inputs'].pop('candidate')
cfg['execution']['prerequisites']=[r for r in cfg['execution']['prerequisites'] if r['stage']!='candidate']
def add(key,stem):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
for key,stem in (('postsaddle','carrand_uncovered_postsaddle_v1'),('postsaddle_verified','carrand_uncovered_postsaddle_v1_verified'),
    ('covered_domain','carrand_unowned_domain_v1'),('covered_domain_verified','carrand_unowned_domain_v1_verified'),
    ('initial_domain','carrand_initial_source_domain_v2'),('initial_domain_verified','carrand_initial_source_domain_verified_v2'),('inventory','carrand_postfit_context_v6')):add(key,stem)
cfg['inputs']['source_plan']=ref(E+'carrand_remaining_fit_columns_plan_v1.json')
stem='carrand_context_growth_dependencies_v1';module='map_carrand_context_growth_v1'
if a.phase=='verify':add('candidate',stem);stem+='_verified';module='verify_carrand_context_growth_v1'
sources={r['path']:r for r in deps['sources']}
for name in ('map_carrand_context_growth_v1','verify_carrand_context_growth_v1','prepare_carrand_context_growth_v1'):sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-context-growth-dependencies-v1|'+cfg['inputs']['postsaddle']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))
