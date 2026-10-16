"""Bind original lone/pass interaction bounds at a cooperative serial boundary."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

TAG='lone_spatial_dependencies_v1'


def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','build','verify'));a=ap.parse_args()
    if a.phase=='hold':
        state=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=state['pid'],creation_filetime=state['creation_filetime'],
            requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            reason='Measure and independently verify original lone read/write window dependencies and interacting pass frames. Finish the active erosion step first. No fitting, terrain edits or changed geography.'))
        print(dict(hold=TAG,controller=state));return
    identity=held(TAG);cfg=read(P+'carrand_postfit_context_v6.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_'+TAG+'.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_'+TAG+'.json')
    cfg['controller_pid']=identity['controller_pid']
    for key,stem in (('component_inventory','carrand_postfit_context_v6'),('component_verified','carrand_postfit_context_verified_v6'),
                     ('pass_records','carrand_postfit_pass_records_v1'),('pass_verified','carrand_postfit_pass_records_verified_v1')):
        r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
    ps=read(cfg['inputs']['pass_records']['path']);plan=read(ps['plan']['path']);cfg['inputs']['held_passes']=plan['inputs']['held_passes']
    membership=read(cfg['inputs']['membership']['path']);support=read(membership['inputs']['fit_support']['path'])
    cfg['inputs']['global_uplands']=support['inputs']['postpass']
    module='survey_carrand_lone_dependencies_v1';stem='carrand_lone_spatial_dependencies_v1'
    if a.phase=='verify':
        r,rr=passed(stem);cfg['inputs']['candidate']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='candidate',receipt=rr,control=r['result']['control']))
        module='verify_carrand_lone_dependencies_v1';stem='carrand_lone_spatial_dependencies_verified_v1'
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-original-lone-window-dependencies-v1|'+cfg['inputs']['component_inventory']['sha256'])
    sources={r['path']:r for r in deps['sources']}
    for name in ('survey_carrand_lone_dependencies_v1','verify_carrand_lone_dependencies_v1','carrand_lone_extent_source_v1','prepare_carrand_lone_dependencies_v1'):
        sources[T+name+'.py']=ref(T+name+'.py')
    p='v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v2.py';sources[p]=ref(p)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',boundary=identity['next_task']))


if __name__=='__main__':main()
