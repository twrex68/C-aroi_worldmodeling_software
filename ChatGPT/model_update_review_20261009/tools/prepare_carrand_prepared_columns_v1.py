"""Prepare serial bounded preservation of every owned prepared height column."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import CHAIN,current,held
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','export','verify'))
    ap.add_argument('--hold',default='prepared_height_columns_v1')
    ap.add_argument('--stem',default='carrand_prepared_height_columns_v1')
    a=ap.parse_args()
    assert a.hold.replace('_','').isalnum() and a.stem.replace('_','').isalnum()
    if a.phase=='hold':
        identity=current()
        save(CHAIN+'HOLD_'+a.hold+'.json',dict(controller_pid=identity['pid'],creation_filetime=identity['creation_filetime'],
            requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            reason='Preserve and independently verify exact owned prepared height columns for126 regions. Complete the active erosion step, then acknowledge a serial bounded export boundary. No fitting or geography change.'))
        print(dict(hold=a.hold,controller_pid=identity['pid']));return
    identity=held(a.hold)
    base=read(P+'carrand_texture_native_returns_v1.json')
    plan=ref(E+'carrand_prepared_height_columns_plan_v1.json')
    cfg=dict(worker_api='profile',controller_pid=identity['controller_pid'],inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],plan=plan,
        driver=ref('ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py'),
        boundary_hold=ref(CHAIN+'HOLD_'+a.hold+'.json'),boundary_ack=ref(CHAIN+'ACK_'+a.hold+'.json')),
        execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',policy=base['execution']['policy'],prerequisites=[]))
    for key,stem in (('followers','carrand_fit_followers_v2'),('followers_verified','carrand_fit_followers_verified_v2'),
                     ('original_preparations_verified','carrand_prepared_fit_membership_verified_v1'),
                     ('additional_preparations_verified','carrand_texture_preparation_verified_v2')):
        rr,rr_ref=passed(stem)
        cfg['inputs'][key]=rr['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr_ref,control=rr['result']['control']))
    stem=a.stem;module='export_carrand_prepared_columns_v1'
    if a.phase=='verify':
        rr,rr_ref=passed(a.stem);cfg['inputs']['candidate']=rr['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='candidate',receipt=rr_ref,control=rr['result']['control']))
        stem+='_verified';module='verify_carrand_prepared_columns_v1'
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-prepared-height-columns-v1|'+plan['sha256'])
    deps=read(base['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for name in ('export_carrand_prepared_columns_v1','verify_carrand_prepared_columns_v1',
                 'prepare_carrand_prepared_columns_v1','plan_carrand_prepared_columns_v1',
                 'inspect_carrand_prepared_column_schema_v1','carrand_controller_identity_v2','carrand_process_identity_v2'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',boundary=identity['next_task']))


if __name__=='__main__':main()
