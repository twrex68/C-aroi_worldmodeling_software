"""Bind source-context plan, exports and independent verification under one hold."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('plan','export','verify'));ap.add_argument('--part',type=int);a=ap.parse_args()
    cfg=read(P+'carrand_remaining_source_part_01_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['controller_pid']=21780
    for key,stem in (('postfit_context','carrand_postfit_context_v5'),('postfit_verified','carrand_postfit_context_verified_v5')):
        r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
    cfg['inputs']['boundary_hold']=ref(E+'carrand_continuation_chain_v2/HOLD_texture_source_v1.json')
    cfg['inputs']['boundary_ack']=ref(E+'carrand_continuation_chain_v2/ACK_texture_source_v1.json')
    ack=read(cfg['inputs']['boundary_ack']['path'])
    assert ack['controller_pid']==21780 and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    assert not (ROOT/E/'carrand_continuation_chain_v2/RELEASE_texture_source_v1.json').exists()
    if a.phase=='plan':module='plan_carrand_texture_source_v1';stem='carrand_texture_source_plan_v1'
    else:
        r,rr=passed('carrand_texture_source_plan_v1');cfg['inputs']['plan']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='texture_source_plan',receipt=rr,control=r['result']['control']))
        plan=read(r['result']['control']['path'])
        if a.phase=='export':
            assert a.part in [p['part'] for p in plan['parts']]
            module='export_carrand_preparation_context_v4';stem='carrand_texture_source_part_%02d_v1'%a.part;cfg['part']=a.part
        else:
            module='verify_carrand_texture_source_v2';stem='carrand_texture_source_verified_v2';cfg['parts']=[]
            for part in plan['parts']:
                r,rr=passed('carrand_texture_source_part_%02d_v1'%part['part'])
                cfg['parts'].append(dict(receipt=rr,control=r['result']['control']))
                cfg['execution']['prerequisites'].append(dict(stage='texture_source_part_%02d'%part['part'],receipt=rr,control=r['result']['control']))
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    sources={r['path']:r for r in deps['sources']}
    for name in ('plan_carrand_texture_source_v1.py','prepare_carrand_texture_source_v1.py','verify_carrand_texture_source_v1.py','verify_carrand_texture_source_v2.py','prepare_carrand_texture_source_v2.py','verify_carrand_context_land_v2.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':main()
