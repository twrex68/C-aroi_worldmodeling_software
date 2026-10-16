"""Serial uncovered current-source planning/export/verification admission."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,current,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

TAG='uncovered_source_v1'
a=argparse.ArgumentParser();a.add_argument('phase',choices=('export','verify'));a.add_argument('--part',type=int);args=a.parse_args()
if args.phase=='hold':
    state=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=state['pid'],creation_filetime=state['creation_filetime'],
        requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        reason='Complete bounded current-source coverage for unresolved original fitting context and verify every paired export. Finish active erosion first. No new erosion ownership or terrain approval.'))
    print(dict(hold=TAG,controller=state));raise SystemExit(0)
state=held(TAG);cfg=read(P+'carrand_texture_raw_context_part_01_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_'+TAG+'.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_'+TAG+'.json')
cfg['controller_pid']=state['controller_pid'];cfg['initial_region']='unowned_source_context_only'
cfg['inputs']['driver']=ref('ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py')
def add(key,stem):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='uncovered_'+key,receipt=rr,control=r['result']['control']))
    return read(r['result']['control']['path'])
add('domain','carrand_unowned_domain_v1');add('domain_verified','carrand_unowned_domain_v1_verified')
stem='carrand_uncovered_source_plan_v1';module='plan_carrand_uncovered_source_v1'
if args.phase!='plan':
    plan=add('plan',stem);assert args.part in [r['part'] for r in plan['parts']]
    cfg['part']=args.part;stem='carrand_uncovered_source_part_%03d_v2'%args.part;module='export_carrand_preparation_context_v5'
    if args.phase=='verify':
        add('candidate',stem);stem+='_verified';module='verify_carrand_uncovered_source_part_v1'
for key,value in list(cfg['inputs'].items()):
    full=ref(value['path']);assert full['sha256']==value['sha256'],key
    if 'bytes' in value:assert full['bytes']==value['bytes'],key
    cfg['inputs'][key]=full
sources={r['path']:r for r in deps['sources']}
for name in ('prepare_carrand_uncovered_source_v1','prepare_carrand_uncovered_source_v2','export_carrand_preparation_context_v5','repair_carrand_context_reference_v5','plan_carrand_uncovered_source_v1','verify_carrand_uncovered_source_part_v1','export_carrand_preparation_context_v4','verify_carrand_context_land_v2'):
    sources[T+name+'.py']=ref(T+name+'.py')
sources[cfg['inputs']['driver']['path']]=cfg['inputs']['driver'];deps['sources']=[sources[k] for k in sorted(sources)]
save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-uncovered-source-v1|'+cfg['inputs']['domain']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))
