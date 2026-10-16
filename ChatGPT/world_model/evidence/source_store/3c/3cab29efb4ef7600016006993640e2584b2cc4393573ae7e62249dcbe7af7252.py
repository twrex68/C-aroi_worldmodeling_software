"""Bound an exhaustive unowned height-context survey at a serial checkpoint."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

TAG='unowned_height_context_v1'


def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','survey','verify'));a=ap.parse_args()
    if a.phase=='hold':
        identity=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=identity['pid'],creation_filetime=identity['creation_filetime'],
            requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            reason='Survey exact retained unowned prepared heights across126 registered preparations, distinguish held/movable/uncovered state and verify every overlap before context reuse. Finish the active erosion step. No source substitution or new growth.'))
        print(dict(hold=TAG,controller=identity));return
    identity=held(TAG);base=read(P+'carrand_prepared_height_columns_v1.json');deps=read(base['inputs']['provenance_dependencies']['path'])
    cfg=dict(worker_api='profile',controller_pid=identity['controller_pid'],inputs=dict(runtime_probe=base['inputs']['runtime_probe'],
        height_plan=ref(E+'carrand_prepared_height_columns_plan_v1.json'),boundary_hold=ref(CHAIN+'HOLD_'+TAG+'.json'),boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json')),
        execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',policy=base['execution']['policy'],prerequisites=[]))
    for key,stem in (('component_inventory','carrand_postfit_context_v6'),('component_verified','carrand_postfit_context_verified_v6'),
        ('height_envelope','carrand_lone_lowering_eligibility_v1'),('height_envelope_verified','carrand_lone_lowering_eligibility_v1_verified'),
        ('owned_heights_verified','carrand_prepared_height_columns_v1_verified'),('pass19_source','carrand_pass19_source_verified_v2'),
        ('pass_records_verified','carrand_postfit_pass_records_verified_v2')):
        r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
    stem='carrand_unowned_height_context_v1';module='survey_carrand_unowned_heights_v1'
    if a.phase=='verify':
        r,rr=passed(stem);cfg['inputs']['candidate']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='candidate',receipt=rr,control=r['result']['control']))
        stem+='_verified';module='verify_carrand_unowned_heights_v1'
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-unowned-height-context-v1|'+cfg['inputs']['height_envelope']['sha256'])
    sources={r['path']:r for r in deps['sources']}
    for name in ('survey_carrand_unowned_heights_v1','verify_carrand_unowned_heights_v1','prepare_carrand_unowned_heights_v1'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=identity['next_task']))


if __name__=='__main__':main()
