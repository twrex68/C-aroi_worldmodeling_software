"""Bind exact recovered post-saddle state at a serial checkpoint."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,current,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

TAG='uncovered_postsaddle_v1'
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','build','verify'));a=ap.parse_args()
if a.phase=='hold':
    s=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=s['pid'],creation_filetime=s['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        reason='Carry original verified pass19 saddle state into recovered source and map remaining numerical dependencies. Finish active erosion first. No new erosion owner or geography change.'))
    print(dict(hold=TAG,controller=s));raise SystemExit(0)
state=held(TAG);cfg=read(P+'carrand_uncovered_source_columns_v1_verified.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['inputs'].pop('candidate');cfg['parts']=[];cfg['execution']['prerequisites']=[]
cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_'+TAG+'.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_'+TAG+'.json')
cfg['controller_pid']=state['controller_pid']
def add(key,stem):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
for key,stem in (('source_columns','carrand_uncovered_source_columns_v1'),('source_verified','carrand_uncovered_source_columns_v1_verified'),
    ('pass19_state','carrand_pass19_saddles_applied_v1'),('pass19_verified','carrand_pass19_saddles_verified_v1'),('pass19_source','carrand_pass19_source_verified_v2')):add(key,stem)
cfg['inputs']['pass19_profile']=ref(P+'carrand_pass19_saddles_applied_v1.json')
stem='carrand_uncovered_postsaddle_v1';module='build_carrand_uncovered_postsaddle_v1'
if a.phase=='verify':add('candidate',stem);stem+='_verified';module='verify_carrand_uncovered_postsaddle_v1'
sources={r['path']:r for r in deps['sources']}
original_profile=read(cfg['inputs']['pass19_profile']['path'])
original_deps=read(original_profile['inputs']['provenance_dependencies']['path'])
for r in original_deps['sources']:
    if r['path'] in sources:assert sources[r['path']]['sha256']==r['sha256']
    sources[r['path']]=r
for name in ('build_carrand_uncovered_postsaddle_v1','verify_carrand_uncovered_postsaddle_v1','prepare_carrand_uncovered_postsaddle_v1','carrand_held_saddles_v1'):
    sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps)
cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-uncovered-postsaddle-v1|'+cfg['inputs']['source_columns']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))
