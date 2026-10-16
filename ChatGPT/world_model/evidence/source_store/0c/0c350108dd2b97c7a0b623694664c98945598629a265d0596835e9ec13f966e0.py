"""Bind a fresh generation to an acknowledged hold and completed diagnostic."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--diagnostic',required=True);ap.add_argument('--stem',required=True)
    ap.add_argument('--hold',required=True);ap.add_argument('--catalogue',type=int,required=True)
    a=ap.parse_args()
    for name in (a.diagnostic,a.stem,a.hold):assert name.replace('_','').isalnum()
    cfg=read(P+a.diagnostic+'.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    diagnostic,dr=passed(a.diagnostic)
    cfg['inputs']['recovery_diagnostic']=diagnostic['result']['control']
    cfg['execution']['prerequisites']=[dict(stage='runtime_diagnostic',receipt=dr,control=diagnostic['result']['control'])]
    ack=read(E+'carrand_continuation_chain_v3/ACK_'+a.hold+'.json')
    identity=held(a.hold)
    assert ack['controller_pid']==identity['controller_pid'] and not ack['worker_active']
    assert cfg['inputs']['boundary_ack']==ref(E+'carrand_continuation_chain_v3/ACK_'+a.hold+'.json')
    assert not (ROOT/E/('carrand_continuation_chain_v3/RELEASE_'+a.hold+'.json')).exists()
    assert a.catalogue>57 and not (ROOT/E/('carrand_data_preservation_v%d.json'%a.catalogue)).exists()
    cfg['catalogue_version']=a.catalogue
    cfg['worker_module']='audit_carrand_preservation_bounded_v2';cfg['worker_source']=ref(T+'audit_carrand_preservation_bounded_v2.py')
    sources={row['path']:row for row in deps['sources']}
    for name in ('audit_carrand_preservation_bounded_v2.py','prepare_carrand_bounded_preservation_v2.py','prepare_carrand_bounded_preservation_v3.py','carrand_controller_identity_v2.py','carrand_process_identity_v2.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+a.stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+a.stem+'_dependencies.json')
    validate_policy(cfg);save(P+a.stem+'.json',cfg);print(E+a.stem+'.json')


if __name__=='__main__':main()
