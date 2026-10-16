"""Bind complete computational source/saddle transfer and independent closure proof."""
import argparse
import ast
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('build','verify'));a=ap.parse_args();held('pass2122_v1')
cfg=read(P+'carrand_pass2122_saddles_verified_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['inputs']['pass_plan']=ref(E+'carrand_postfit_pass_plan_v3.json')
def add(key,stem):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='growth_saddle_'+key,receipt=rr,control=r['result']['control']))
for key,stem in (('complete_sources','carrand_growth_sources_complete_v1'),('all_pass_records','carrand_postfit_pass_records_v3'),('all_pass_records_verified','carrand_postfit_pass_records_verified_v3'),('inventory','carrand_postfit_context_v6'),('active_context','carrand_context_growth_dependencies_v1'),('active_context_verified','carrand_context_growth_dependencies_v1_verified')):add(key,stem)
stem='carrand_growth_postsaddle_sources_v1';module='build_carrand_growth_saddle_sources_v1'
if a.phase=='verify':add('candidate',stem);stem='carrand_growth_postsaddle_sources_verified_v1';module='verify_carrand_growth_saddle_sources_v1'
sources={r['path']:r for r in deps['sources']}
for name in ('carrand_growth_saddle_sources_v1','build_carrand_growth_saddle_sources_v1','verify_carrand_growth_saddle_sources_v1','prepare_carrand_growth_saddle_sources_v1'):
    ast.parse((ROOT/T/(name+'.py')).read_text(encoding='utf-8'));sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-complete-computation-only-postsaddle-v1|'+cfg['inputs']['complete_sources']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
