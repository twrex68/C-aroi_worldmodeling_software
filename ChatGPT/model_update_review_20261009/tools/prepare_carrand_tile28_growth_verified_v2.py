"""Bind independent complete tile-clock and preserved-operand checks."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_tile28_growth_verified_v2'
    module='verify_carrand_tile28_growth_v2'
    old,old_receipt=passed('carrand_tile28_growth_v1')
    new,new_receipt=passed('carrand_tile28_growth_v2')
    halo,halo_receipt=passed('carrand_tile28_halo_verified_v2')
    base=read(P+'carrand_tile28_growth_v2.json')
    deps=read(base['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in (module,'prepare_carrand_tile28_growth_verified_v2'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[name] for name in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg=dict(worker_api='profile',inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        pre_growth_v1=old['result']['control'],
        pre_growth_v2=new['result']['control'],
        halo_context=base['inputs']['halo_context'],
        provenance_dependencies=ref(P+stem+'_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
          policy=base['execution']['policy'],prerequisites=[
              dict(stage='first_preparation',receipt=old_receipt,control=old['result']['control']),
              dict(stage='clock_retaining_preparation',receipt=new_receipt,control=new['result']['control']),
              dict(stage='verified_halo',receipt=halo_receipt,control=halo['result']['control'])]),
        worker_module=module,worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-tile28-clock-and-stamp-geometry-proof-v2')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json'))


if __name__=='__main__':main()
