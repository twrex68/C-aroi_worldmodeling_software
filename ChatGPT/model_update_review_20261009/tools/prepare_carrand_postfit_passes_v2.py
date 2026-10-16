"""Add verified context-only pass19 to the preserved original pass record set."""
import argparse
import copy
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('plan','assemble','verify'));a=ap.parse_args()
    state=held('pass19_context_v1');plan_path=E+'carrand_postfit_pass_plan_v2.json'
    if a.phase=='plan':
        plan=copy.deepcopy(read(E+'carrand_postfit_pass_plan_v1.json'))
        g,gr=passed('carrand_pass19_geometry_v2');app,ar=passed('carrand_pass19_saddles_applied_v1');v,vr=passed('carrand_pass19_saddles_verified_v1')
        geo=read(g['result']['control']['path']);application=read(app['result']['control']['path']);proof=read(v['result']['control']['path'])
        assert proof['inputs']['held_geometry']==g['result']['control'] and proof['inputs']['saddle_application']==app['result']['control']
        assert proof['saddle_application_verified'] and application['source_context_only'] and application['counts']['post_saddle_selected']==0
        assert [r['global_label'] for r in geo['records']]==[19]
        plan['sources'].append(dict(region='pass019_context_only',geometry=g['result']['control'],application=app['result']['control'],verification=v['result']['control'],
            geometry_receipt=gr,application_receipt=ar,verification_receipt=vr,original_application_profile=ref(P+'carrand_pass19_saddles_applied_v1.json'),
            geometry_payload=geo['payload'],application_payload=application['payload'],native_bbox=geo['native_bbox'],labels=[19],shaped_labels=[19]))
        plan.update(available_global_labels=sorted(plan['available_global_labels']+[19]),available_shaped_labels=sorted(plan['available_shaped_labels']+[19]),
            unbound_global_labels=[21,22],previous_plan=ref(E+'carrand_postfit_pass_plan_v1.json'),
            scope='All previous original pass records plus the independently reconstructed context-only pass19. No new erosion ownership. Combined export, fresh complete-record replay and refined-envelope coverage verification follow.')
        for key,stem in (('height_envelope','carrand_lone_lowering_eligibility_v1'),('height_envelope_verified','carrand_lone_lowering_eligibility_v1_verified'),('previous_records','carrand_postfit_pass_records_v1')):
            r,_=passed(stem);plan['inputs'][key]=r['result']['control']
        save(plan_path,plan);print(dict(plan=plan_path,records=20,shaped=11));return
    cfg=read(P+'carrand_postfit_pass_records_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['inputs']['plan']=ref(plan_path);cfg['controller_pid']=state['controller_pid']
    cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_pass19_context_v1.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_pass19_context_v1.json')
    r,rr=passed('carrand_pass19_saddles_verified_v1');cfg['inputs']['pass19_verified']=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='pass19_verified',receipt=rr,control=r['result']['control']))
    module='export_carrand_postfit_passes_v2';stem='carrand_postfit_pass_records_v2'
    if a.phase=='verify':
        r,rr=passed(stem);cfg['inputs']['candidate']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='pass19_combined_records',receipt=rr,control=r['result']['control']))
        module='verify_carrand_postfit_passes_v2';stem='carrand_postfit_pass_records_verified_v2'
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-original-pass-records-with19-v2|'+cfg['inputs']['plan']['sha256'])
    sources={r['path']:r for r in deps['sources']}
    for name in ('prepare_carrand_postfit_passes_v2','export_carrand_postfit_passes_v2','verify_carrand_postfit_passes_v2','prepare_carrand_pass19_record_workers_v1'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))


if __name__=='__main__':main()
