"""Serial, bounded source-plan and export jobs for 52 computation-only regions."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,current,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

TAG='growth_source_v1'
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','plan','verify','export'));ap.add_argument('--part',type=int);a=ap.parse_args()
if a.phase=='hold':
    s=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=s['pid'],creation_filetime=s['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Prepare complete computation-only source regions, physical exclusions and saved source arrays. Finish active erosion first. Existing fitting targets stay fixed.'))
    print(dict(hold=TAG,controller=s));raise SystemExit(0)
state=held(TAG);cfg=read(P+'carrand_uncovered_source_part_001_v2.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
keep=('source_binding','source','driver','runtime_probe','terrain','background_profile','pocket_verification','native_bank_control','native_valley_control')
cfg['inputs']={k:v for k,v in cfg['inputs'].items() if k in keep};cfg['execution']['prerequisites']=[g for g in cfg['execution']['prerequisites'] if g['stage'] in ('native_source','geometry')]
cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_'+TAG+'.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_'+TAG+'.json')
cfg['controller_pid']=state['controller_pid'];cfg['initial_region']='computation_only_sources';cfg['parts']=[]
def add(key,stem):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='growth_source_'+key,receipt=rr,control=r['result']['control']));return read(r['result']['control']['path'])
dep=add('dependencies','carrand_context_growth_dependencies_v1');add('verified','carrand_context_growth_dependencies_v1_verified')
add('inventory','carrand_postfit_context_v6')
cfg['inputs']['ownership_scope']=ref(P+'carrand_context_ownership_scope_v1.json')
cfg['inputs']['held_passes']=dep['inputs']['held_passes']
cfg['inputs']['operator_adaptation']=ref(E+'carrand_growth_source_adaptation_v1.json')
cfg['registered_target_regions']=sorted(r['initial_region'] for r in read(dep['inputs']['source_plan']['path'])['regions'])
assert len(cfg['registered_target_regions'])==126
cfg['already_prepared_regions']=cfg['registered_target_regions']
stem='carrand_growth_source_plans_v2';module='plan_carrand_growth_sources_v1'
if a.phase in ('verify','export'):
    plan=add('plan',stem)
    if a.phase=='verify':stem='carrand_growth_source_plans_verified_v2';module='verify_carrand_growth_sources_v1'
    else:
        add('plan_verification','carrand_growth_source_plans_verified_v2')
        assert a.part in [p['part'] for p in plan['parts']]
        cfg['part']=a.part;stem='carrand_growth_source_part_%03d_v2'%a.part;module='export_carrand_preparation_context_v5'
sources={r['path']:r for r in deps['sources']}
for name in ('stage_carrand_growth_source_v1','prepare_carrand_growth_source_v1','prepare_carrand_growth_source_v2','repair_carrand_growth_source_profile_v2','plan_carrand_growth_sources_v1','verify_carrand_growth_sources_v1','export_carrand_preparation_context_v5','carrand_controller_identity_v2'):
    sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-computation-only-source-v1|'+cfg['inputs']['dependencies']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))
