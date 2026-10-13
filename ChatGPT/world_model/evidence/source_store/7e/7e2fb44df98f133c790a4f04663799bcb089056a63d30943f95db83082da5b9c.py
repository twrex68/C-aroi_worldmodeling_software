"""Scoped raw-context profiles under a fresh cooperative controller boundary."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy

HOLD='texture_context_v1'


def add(cfg,key,stem):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='raw_context_'+key,receipt=rr,control=r['result']['control']))
    return read(r['result']['control']['path'])


def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('plan','part','assemble','verify'));ap.add_argument('--part',type=int);a=ap.parse_args()
    cfg=read(P+('carrand_texture_region_source_part_01_v1' if a.phase=='part' else 'carrand_texture_numeric_sources_verified_v1')+'.json')
    add(cfg,'complete_sources','carrand_texture_numeric_sources_verified_v1')
    if a.phase=='plan':
        add(cfg,'reuse','carrand_texture_context_reuse_v1')
        cfg['inputs']['support']=ref(E+'carrand_texture_preparation_support_v1.work/CARRAND_REMAINING_PREPARATION_SUPPORT_v1.json')
        module='plan_carrand_texture_raw_context_v1';stem='carrand_texture_raw_context_plan_v1'
    else:
        plan=add(cfg,'plan','carrand_texture_raw_context_plan_v1')
        if a.phase=='part':
            cfg['part']=a.part;module='export_carrand_preparation_context_v4';stem='carrand_texture_raw_context_part_%02d_v1'%a.part
        else:
            cfg['parts']=[]
            for part in plan['parts']:
                r,rr=passed('carrand_texture_raw_context_part_%02d_v1'%part['part']);cfg['parts'].append(dict(receipt=rr,control=r['result']['control']))
            module='assemble_carrand_texture_raw_context_v1' if a.phase=='assemble' else 'verify_carrand_texture_raw_context_v1'
            stem='carrand_texture_raw_contexts_v1' if a.phase=='assemble' else 'carrand_texture_raw_contexts_verified_v1'
            if a.phase=='verify':add(cfg,'candidate','carrand_texture_raw_contexts_v1')
    cfg['inputs']['boundary_hold']=ref(E+'carrand_continuation_chain_v2/HOLD_'+HOLD+'.json')
    cfg['inputs']['boundary_ack']=ref(E+'carrand_continuation_chain_v2/ACK_'+HOLD+'.json')
    ack=read(cfg['inputs']['boundary_ack']['path'])
    assert ack['controller_pid']==21780 and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    assert not (ROOT/E/('carrand_continuation_chain_v2/RELEASE_'+HOLD+'.json')).exists()
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    old=read(P+'carrand_remaining_context_survey_v1.json')
    sources.update({r['path']:r for r in read(old['inputs']['provenance_dependencies']['path'])['sources']})
    for name in ('prepare_carrand_texture_raw_context_v1.py','carrand_durable_metadata_v1.py',module+'.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':main()
