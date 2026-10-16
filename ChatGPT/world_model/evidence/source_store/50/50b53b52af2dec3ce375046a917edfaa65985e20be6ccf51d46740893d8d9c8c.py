"""Reconstruct overlapping pass21/22 effects together in original global order."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

TAG='pass2122_v1';PLAN=E+'carrand_pass2122_context_plan_v1.json'
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','export','verify','geometry','donors','noise','apply','check'));ap.add_argument('--noise-id',choices=('start12','start6','start3','rim6'));a=ap.parse_args()
if a.phase=='hold':
    s=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=s['pid'],creation_filetime=s['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Reconstruct overlapping original pass21/22 effects as one ordered context, preserving exact source, geometry, donors and global noise. Finish active erosion first; no new fitting targets or erosion ownership.'))
    print(dict(hold=TAG,controller=s));raise SystemExit(0)
state=held(TAG);cfg=read(P+'carrand_growth_source_part_001_v2.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['execution']['prerequisites']=[g for g in cfg['execution']['prerequisites'] if g['stage'] in ('native_source','geometry')]
keep=('source_binding','source','driver','runtime_probe','terrain','background_profile','pocket_verification','native_bank_control','native_valley_control','held_passes','ownership_scope')
cfg['inputs']={k:v for k,v in cfg['inputs'].items() if k in keep}
cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_'+TAG+'.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_'+TAG+'.json')
cfg['controller_pid']=state['controller_pid'];cfg['initial_region']='pass021_022_context_only';cfg['parts']=[]
def add(key,stem):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='pass2122_'+key,receipt=rr,control=r['result']['control']));return read(r['result']['control']['path'])
complete=add('complete_context_sources','carrand_growth_sources_complete_v1');assert complete['held_pass_regions']==[dict(initial_region=195,passes=[19,21,22])]
cfg['inputs']['operator_adaptation']=ref(E+'carrand_pass2122_operator_adaptation_v1.json')
if a.phase=='export':
    passes=read(cfg['inputs']['held_passes']['path']);rows=[r for r in passes['components'] if r['label'] in (21,22)];assert [r['label'] for r in rows]==[21,22]
    boxes=[r['padded_bbox'] for r in rows];u=[min(b[0] for b in boxes),max(b[1] for b in boxes),min(b[2] for b in boxes),max(b[3] for b in boxes)]
    outer=[u[0]-2,u[1]+2,u[2]-2,u[3]+2];inner=[u[0]-1,u[1]+1,u[2]-1,u[3]+1]
    assert outer==[4687,4809,3348,3513]
    def overlaps(b):return outer[0]<b[1] and b[0]<outer[1] and outer[2]<b[3] and b[2]<outer[3]
    assert not any(overlaps(r['padded_bbox']) for r in passes['components'] if r['label'] not in (21,22))
    tiles=[dict(id='pass2122_'+name,bbox=b,cells=(b[1]-b[0])*(b[3]-b[2]),initial_region=cfg['initial_region']) for name,b in (('outer',outer),('inner',inner))]
    save(PLAN,dict(passed=True,metadata_only=True,initial_region=cfg['initial_region'],native_shape=[7572,8192],native_bbox=outer,alternate_export_bbox=inner,held_pass_dependencies=rows,parts=[dict(part=1,tiles=tiles)],tiles=tiles,inputs=dict(held_passes=cfg['inputs']['held_passes'],complete_context_sources=cfg['inputs']['complete_context_sources'],driver=cfg['inputs']['driver']),source_context_only=True,new_erosion_ownership=False,whole_fits_complete=False,scope='Complete overlapping pass21/22 support together in original global order, independently exported in two enclosing frames. No new growth owner, fitting target or geography.'))
cfg['inputs']['plan']=ref(PLAN)
module={'export':'export_carrand_preparation_context_v5','verify':'verify_carrand_pass2122_context_v1','geometry':'build_carrand_held_region_geometry_v1','donors':'build_carrand_held_donors_v1','noise':'build_carrand_held_noise_v2','apply':'build_carrand_pass2122_saddle_state_v1','check':'verify_carrand_pass2122_saddle_state_v1'}[a.phase]
stem={'export':'carrand_pass2122_source_exports_v1','verify':'carrand_pass2122_source_verified_v1','geometry':'carrand_pass2122_geometry_v1','donors':'carrand_pass2122_donors_v1','noise':'carrand_pass2122_noise_'+str(a.noise_id)+'_v1','apply':'carrand_pass2122_saddles_applied_v1','check':'carrand_pass2122_saddles_verified_v1'}[a.phase]
if a.phase=='export':cfg['part']=1
elif a.phase=='verify':add('candidate','carrand_pass2122_source_exports_v1')
else:
    add('regional_source','carrand_pass2122_source_verified_v1')
    if a.phase!='geometry':add('held_geometry','carrand_pass2122_geometry_v1')
specs={f'start{s}':dict(id=f'start{s}',scale_km=s,keys=['lp','lem_v19','pass_start',s],octaves=2,driver_dtype='<f4') for s in (12,6,3)}
specs['rim6']=dict(id='rim6',scale_km=6,keys=['lp','lem_v20','pass_rim',6],octaves=2,driver_dtype='<f8')
if a.phase=='noise':
    assert a.noise_id;cfg['noise']=specs[a.noise_id];cfg['inputs']['noise_source']=ref('v3_new_world/modeling/scripts/cearoi_noise_v1.py')
if a.phase in ('apply','check'):
    add('saddle_donors','carrand_pass2122_donors_v1');cfg['noises']={}
    for key in specs:
        r,rr=passed('carrand_pass2122_noise_'+key+'_v1');cfg['noises'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='joint_noise_'+key,receipt=rr,control=r['result']['control']))
    if a.phase=='check':add('saddle_application','carrand_pass2122_saddles_applied_v1')
sources={r['path']:r for r in deps['sources']};prior=read(P+'carrand_pass19_saddles_verified_v1.json')
for r in read(prior['inputs']['provenance_dependencies']['path'])['sources']:
    if r['path'] in sources:assert sources[r['path']]['sha256']==r['sha256']
    sources[r['path']]=r
for name in ('stage_carrand_pass2122_v1','prepare_carrand_pass2122_v1','verify_carrand_pass2122_context_v1','build_carrand_pass2122_saddle_state_v1','verify_carrand_pass2122_saddle_state_v1',module):sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-original-pass2122-context-v1|'+cfg['inputs']['plan']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))
