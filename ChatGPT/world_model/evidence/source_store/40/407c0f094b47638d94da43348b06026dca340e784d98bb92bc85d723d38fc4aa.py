"""Fresh preservation route gated by the completed runtime diagnostic."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    cfg=read(P+'carrand_follower_runtime_diagnostic_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    diagnostic,dr=passed('carrand_follower_runtime_diagnostic_v1')
    cfg['inputs']['recovery_diagnostic']=diagnostic['result']['control']
    cfg['inputs']['audit_incident']=ref(E+'carrand_preservation_native_fault_v2.json')
    cfg['execution']['prerequisites']=[dict(stage='runtime_diagnostic',receipt=dr,control=diagnostic['result']['control'])]
    assert not (ROOT/E/'carrand_continuation_chain_v2/RELEASE_fit_followers_v1.json').exists()
    cfg['worker_module']='audit_carrand_preservation_bounded_v1';cfg['worker_source']=ref(T+'audit_carrand_preservation_bounded_v1.py')
    sources={row['path']:row for row in deps['sources']}
    for name in ('audit_carrand_preservation_bounded_v1.py','prepare_carrand_bounded_preservation_v1.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    stem='carrand_bounded_preservation_v1'
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':main()
