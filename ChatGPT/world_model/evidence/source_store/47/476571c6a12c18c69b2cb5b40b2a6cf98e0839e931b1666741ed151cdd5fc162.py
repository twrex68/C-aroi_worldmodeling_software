"""Admit saved pass-record assembly and replay only at a serial boundary."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

TAG='postfit_pass_records_v1'


def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','build','verify'));a=ap.parse_args()
    if a.phase=='hold':
        state=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=state['pid'],creation_filetime=state['creation_filetime'],
            requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            reason='Assemble retained complete pass geometry and seeded saddle records, independently replay the original records, and check current spatial coverage. Finish the active erosion step first. No fitted terrain or geography change.'))
        print(dict(hold=TAG,controller=state));return
    identity=held(TAG);cfg=read(P+'carrand_postfit_context_v6.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['inputs']['plan']=ref(E+'carrand_postfit_pass_plan_v1.json')
    cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_'+TAG+'.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_'+TAG+'.json')
    cfg['controller_pid']=identity['controller_pid']
    plan=read(cfg['inputs']['plan']['path'])
    for row in plan['sources']:
        cfg['execution']['prerequisites'].append(dict(stage='original_saddles_'+str(row['region']),receipt=row['verification_receipt'],control=row['verification']))
    module='export_carrand_postfit_passes_v1';stem='carrand_postfit_pass_records_v1'
    if a.phase=='verify':
        candidate,cr=passed(stem);cfg['inputs']['candidate']=candidate['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='record_export',receipt=cr,control=candidate['result']['control']))
        module='verify_carrand_postfit_passes_v1';stem='carrand_postfit_pass_records_verified_v1'
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-original-pass-records-v1|'+cfg['inputs']['plan']['sha256'])
    sources={r['path']:r for r in deps['sources']}
    for name in ('inspect_carrand_postfit_pass_records_v1','plan_carrand_postfit_passes_v1','carrand_postfit_pass_records_v1',
                 'export_carrand_postfit_passes_v1','verify_carrand_postfit_passes_v1','prepare_carrand_postfit_passes_v1',
                 'carrand_held_saddles_v1'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',boundary=identity['next_task']))


if __name__=='__main__':main()
