"""Bind independent sparse raw-overlay verification to saved owner evidence."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_type3_raw_overlay_verified_v1'
    module='verify_carrand_type3_raw_overlay_v1'
    overlay,overlay_receipt=passed('carrand_type3_raw_overlay_v1')
    base=read(P+'carrand_type3_raw_overlay_v1.json')
    deps=read(base['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for title in (module,'prepare_carrand_type3_raw_overlay_verified_v1'):
        sources[T+title+'.py']=ref(T+title+'.py')
    deps['sources']=[sources[key] for key in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg=dict(worker_api='profile',inputs={**base['inputs'],
        'overlay':overlay['result']['control'],
        'provenance_dependencies':ref(P+stem+'_dependencies.json')},
        execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
                       policy=base['execution']['policy'],prerequisites=[
                           *base['execution']['prerequisites'],
                           dict(stage='candidate_raw_overlay',receipt=overlay_receipt,
                                control=overlay['result']['control'])]),
        worker_module=module,worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-type3-sparse-raw-overlay-independent-check-v1')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json'))


if __name__=='__main__':main()
