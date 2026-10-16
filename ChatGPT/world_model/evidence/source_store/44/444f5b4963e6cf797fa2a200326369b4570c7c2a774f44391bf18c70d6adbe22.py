"""Bind all passed source parts to complete coverage collection and replay."""
import argparse
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy

ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('collect','verify'));a=ap.parse_args()
state=held('uncovered_source_v1');cfg=read(P+'carrand_uncovered_source_part_001_v2_verified.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['inputs'].pop('candidate');cfg['execution']['prerequisites']=[r for r in cfg['execution']['prerequisites'] if r['stage']!='uncovered_candidate']
cfg['inputs']['held_passes']=ref(E+'carrand_held_pass_support_v1.work/CARRAND_HELD_PASS_SUPPORT_v1.json')
plan=read(cfg['inputs']['plan']['path']);cfg['parts']=[]
for part in plan['parts']:
    stem='carrand_uncovered_source_part_%03d_v2'%part['part'];r,rr=passed(stem);v,vr=passed(stem+'_verified')
    cfg['parts'].append(dict(part=part['part'],candidate=r['result']['control'],verification=v['result']['control']))
    cfg['execution']['prerequisites'].extend([dict(stage='source_%03d'%part['part'],receipt=rr,control=r['result']['control']),dict(stage='source_verified_%03d'%part['part'],receipt=vr,control=v['result']['control'])])
stem='carrand_uncovered_source_columns_v1';module='collect_carrand_uncovered_source_v1'
if a.phase=='verify':
    r,rr=passed(stem);cfg['inputs']['candidate']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='collected_source',receipt=rr,control=r['result']['control']))
    stem+='_verified';module='verify_carrand_uncovered_columns_v1'
sources={r['path']:r for r in deps['sources']}
for name in ('collect_carrand_uncovered_source_v1','verify_carrand_uncovered_columns_v1','prepare_carrand_uncovered_collection_v1'):
    sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps)
cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');cfg['execution']['phase']='policy-check'
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-uncovered-complete-source-v1|'+cfg['inputs']['plan']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))
