"""Bind maximal-domain lowering refinement at one cooperative serial boundary."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current, held, CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

TAG = 'lone_lowering_eligibility_v1'


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('phase', choices=('hold','build','verify')); a = ap.parse_args()
    if a.phase == 'hold':
        state = current()
        save(CHAIN+'HOLD_'+TAG+'.json', dict(controller_pid=state['pid'], creation_filetime=state['creation_filetime'],
            requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            reason='Refine conservative lone lowering height dependencies with original maximal-domain eligibility; retain full cone/fill/ring contexts and independently check original-source masks. Finish the active step. No new erosion or terrain change.'))
        print(dict(hold=TAG,controller=state)); return
    identity = held(TAG); cfg = read(P+'carrand_lone_spatial_dependencies_v1.json')
    deps = read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['inputs']['boundary_hold'] = ref(CHAIN+'HOLD_'+TAG+'.json'); cfg['inputs']['boundary_ack'] = ref(CHAIN+'ACK_'+TAG+'.json')
    cfg['controller_pid'] = identity['controller_pid']
    for key, stem in (('spatial_bounds','carrand_lone_spatial_dependencies_v1'),('spatial_verified','carrand_lone_spatial_dependencies_verified_v2'),
                      ('secondary_columns','carrand_fit_columns_secondary_v1'),('secondary_verified','carrand_fit_columns_secondary_v1_verified'),
                      ('upland_columns','carrand_fit_columns_upland_source_v1')):
        r, rr = passed(stem); cfg['inputs'][key] = r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage=key, receipt=rr, control=r['result']['control']))
    module = 'survey_carrand_lone_dependencies_v2'; stem = 'carrand_lone_lowering_eligibility_v1'
    if a.phase == 'verify':
        r, rr = passed(stem); cfg['inputs']['candidate'] = r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='candidate',receipt=rr,control=r['result']['control']))
        module = 'verify_carrand_lone_eligibility_v1'; stem += '_verified'
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-maximal-domain-lowering-v1|'+cfg['inputs']['spatial_bounds']['sha256'])
    sources = {r['path']:r for r in deps['sources']}
    for name in ('survey_carrand_lone_dependencies_v2','verify_carrand_lone_eligibility_v1','carrand_lone_lower_eligibility_v1','prepare_carrand_lone_eligibility_v1'):
        sources[T+name+'.py'] = ref(T+name+'.py')
    deps['sources'] = [sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps); cfg['inputs']['provenance_dependencies'] = ref(P+stem+'_dependencies.json')
    validate_policy(cfg); save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',boundary=identity['next_task']))


if __name__ == '__main__': main()
