"""Bind bounded support measurement under a fresh cooperative controller hold."""
import argparse
import ast
import datetime
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='growth_preparation_support_v1'
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','measure','verify'));a=ap.parse_args()
if a.phase=='hold':
    s=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=s['pid'],creation_filetime=s['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Measure native preparation context for all52 verified computational components; finish current erosion step, then run serial bounded inspection. Preserve fitting targets and original formulas.'))
    print(dict(hold=TAG,controller=s));raise SystemExit(0)
s=held(TAG);cfg=read(P+'carrand_growth_postsaddle_sources_verified_v2.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['inputs'].update(boundary_hold=ref(CHAIN+'HOLD_'+TAG+'.json'),boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'))
cfg['controller_pid']=s['controller_pid']
for key,stem in (('candidate','carrand_growth_postsaddle_sources_v1'),('candidate_verified','carrand_growth_postsaddle_sources_verified_v2')):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='support_'+key,receipt=rr,control=r['result']['control']))
cfg['inputs']['support_adaptation']=ref(E+'carrand_growth_preparation_support_adaptation_v1.json')
sources={r['path']:r for r in deps['sources']}
for name in ('stage_carrand_growth_preparation_support_v1','inspect_carrand_growth_preparation_support_v1','run_carrand_growth_preparation_support_v1','verify_carrand_growth_preparation_support_v1','prepare_carrand_growth_preparation_support_v1'):
    ast.parse((ROOT/T/(name+'.py')).read_text(encoding='utf-8'));sources[T+name+'.py']=ref(T+name+'.py')
stem='carrand_growth_preparation_support_v1';module='run_carrand_growth_preparation_support_v1'
if a.phase=='verify':
    r,rr=passed(stem);cfg['inputs']['support']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='measured_support',receipt=rr,control=r['result']['control']))
    stem='carrand_growth_preparation_support_verified_v1';module='verify_carrand_growth_preparation_support_v1'
deps['sources']=[sources[k] for k in sorted(sources)]
save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-original-computational-context-support-v1|'+cfg['inputs']['candidate']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=s['next_task']))
