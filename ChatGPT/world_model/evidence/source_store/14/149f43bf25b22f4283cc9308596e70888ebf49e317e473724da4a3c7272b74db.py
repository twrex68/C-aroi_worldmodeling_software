"""Pin an independent pass-row reproduction after the original export passed."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_bounded_job_v1 import ROOT
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_large_owner_pass_rows_verified_v1'
    for suffix in ('.json','_dependencies.json'):
        if (ROOT/(P+stem+suffix)).exists():raise FileExistsError(P+stem+suffix)
    prior,receipt=passed('carrand_large_owner_pass_rows_v1')
    control=prior['result']['control']
    template=read(P+'carrand_large_owner_pass_rows_v1.json')
    cfg=dict(template)
    cfg['inputs']=dict(template['inputs'])
    cfg['inputs']['pass_rows_control']=control
    cfg['execution']=dict(template['execution'])
    cfg['execution']['prerequisites']=[
        dict(stage='original_global_pass_rows',receipt=receipt,control=control)]
    cfg['worker_module']='verify_carrand_large_owner_pass_rows_v1'
    cfg['worker_source']=ref(T+'verify_carrand_large_owner_pass_rows_v1.py')
    cfg['algorithm_signature']='carrand-independent-global-pass-rows-v1'
    deps=read(template['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in ('verify_carrand_large_owner_pass_rows_v1.py',
                 'prepare_carrand_large_owner_pass_rows_verified_v1.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[key] for key in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',selected_rows=(16,19,20,21,22)))


if __name__=='__main__':main()
