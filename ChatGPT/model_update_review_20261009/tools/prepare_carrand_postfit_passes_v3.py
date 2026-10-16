"""Bind all22 original pass records, including joint context-only passes21/22."""
import argparse
import copy
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('plan','assemble','verify'));a=ap.parse_args()
state=held('pass2122_v1');plan_path=E+'carrand_postfit_pass_plan_v3.json'
if a.phase=='plan':
    plan=copy.deepcopy(read(E+'carrand_postfit_pass_plan_v2.json'))
    g,gr=passed('carrand_pass2122_geometry_v1');app,ar=passed('carrand_pass2122_saddles_applied_v1');v,vr=passed('carrand_pass2122_saddles_verified_v1')
    geo=read(g['result']['control']['path']);application=read(app['result']['control']['path']);proof=read(v['result']['control']['path'])
    assert proof['inputs']['held_geometry']==g['result']['control'] and proof['inputs']['saddle_application']==app['result']['control']
    assert proof['saddle_application_verified'] and application['source_context_only'] and application['counts']['post_saddle_selected']==0
    labels=[r['global_label'] for r in geo['records']];shaped=[r['global_label'] for r in geo['records'] if r['metadata']['skip'] is None]
    assert labels==[21,22] and shaped==[21,22]
    plan['sources'].append(dict(region='pass021_022_context_only',geometry=g['result']['control'],application=app['result']['control'],verification=v['result']['control'],geometry_receipt=gr,application_receipt=ar,verification_receipt=vr,original_application_profile=ref(P+'carrand_pass2122_saddles_applied_v1.json'),geometry_payload=geo['payload'],application_payload=application['payload'],native_bbox=geo['native_bbox'],labels=labels,shaped_labels=shaped))
    plan.update(available_global_labels=sorted(plan['available_global_labels']+labels),available_shaped_labels=sorted(plan['available_shaped_labels']+shaped),unbound_global_labels=[],previous_plan=ref(E+'carrand_postfit_pass_plan_v2.json'),scope='All22 original pass candidates and13 shaped records are bound, including the joint original21/22 effects needed by complete computational source region195. No new erosion owner or fitting target. Combined exact-record replay follows; numerical fitting remains pending.')
    r,_=passed('carrand_postfit_pass_records_v2');plan['inputs']['previous_records']=r['result']['control']
    r,_=passed('carrand_growth_sources_complete_v1');plan['inputs']['complete_context_sources']=r['result']['control']
    assert plan['available_global_labels']==list(range(1,23));save(plan_path,plan);print(dict(plan=plan_path,records=22,shaped=13));raise SystemExit(0)
cfg=read(P+'carrand_postfit_pass_records_v2.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['inputs']['plan']=ref(plan_path);cfg['controller_pid']=state['controller_pid']
cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_pass2122_v1.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_pass2122_v1.json')
r,rr=passed('carrand_pass2122_saddles_verified_v1');cfg['inputs']['pass2122_verified']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='pass2122_verified',receipt=rr,control=r['result']['control']))
module='export_carrand_postfit_passes_v2';stem='carrand_postfit_pass_records_v3'
if a.phase=='verify':
    r,rr=passed(stem);cfg['inputs']['candidate']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='all22_combined_records',receipt=rr,control=r['result']['control']));module='verify_carrand_postfit_passes_v2';stem='carrand_postfit_pass_records_verified_v3'
sources={r['path']:r for r in deps['sources']}
for name in ('prepare_carrand_postfit_passes_v3',module):sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-all22-original-pass-records-v3|'+cfg['inputs']['plan']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))
