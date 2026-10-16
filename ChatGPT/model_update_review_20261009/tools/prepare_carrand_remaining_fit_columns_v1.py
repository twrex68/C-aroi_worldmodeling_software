"""Prepare three remaining column packs serially at one acknowledged boundary."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','export','verify'))
    ap.add_argument('--pack',choices=('secondary','upland_source','stamp_source'))
    ap.add_argument('--hold',default='remaining_fit_columns_v1');a=ap.parse_args()
    if a.phase=='hold':
        identity=current();save(CHAIN+'HOLD_'+a.hold+'.json',dict(controller_pid=identity['pid'],creation_filetime=identity['creation_filetime'],
            requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            reason='Export and independently verify remaining original owned fitting masks, upland controls and stamp references in three bounded serial packs. Finish the active erosion step first; no fitting or geography change.'))
        print(dict(hold=a.hold,controller=identity));return
    identity=held(a.hold);assert a.pack
    cfg=read(P+'carrand_prepared_height_columns_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['inputs']['plan']=ref(E+'carrand_remaining_fit_columns_plan_v1.json')
    cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_'+a.hold+'.json')
    cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_'+a.hold+'.json')
    cfg['controller_pid']=identity['controller_pid'];cfg['column_pack']=a.pack
    h,hr=passed('carrand_prepared_height_columns_v1_verified');cfg['inputs']['height_columns_verified']=h['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='prepared_heights',receipt=hr,control=h['result']['control']))
    module='export_carrand_remaining_fit_columns_v1';stem='carrand_fit_columns_'+a.pack+'_v1'
    if a.phase=='verify':
        result,rr=passed(stem);cfg['inputs']['candidate']=result['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='candidate',receipt=rr,control=result['result']['control']))
        module='verify_carrand_remaining_fit_columns_v1';stem+='_verified'
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-remaining-fit-columns-v1|'+a.pack+'|'+cfg['inputs']['plan']['sha256'])
    sources={r['path']:r for r in deps['sources']}
    for name in ('export_carrand_remaining_fit_columns_v1','verify_carrand_remaining_fit_columns_v1',
                 'prepare_carrand_remaining_fit_columns_v1','plan_carrand_remaining_fit_columns_v1',
                 'export_carrand_fit_fields_v2'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',boundary=identity['next_task']))


if __name__=='__main__':main()
