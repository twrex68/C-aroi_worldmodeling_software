"""Pin complete source, domain and verified pass rows for global donor export."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_bounded_job_v1 import ROOT
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_large_owner_pass_donors_v1'
    for suffix in ('.json','_dependencies.json'):
        if (ROOT/(P+stem+suffix)).exists():raise FileExistsError(P+stem+suffix)
    template=read(P+'carrand_large_owner_pass_rows_v1.json')
    cfg=dict(template)
    cfg['inputs']={key:value for key,value in template['inputs'].items()
                   if key in ('runtime_probe','full_native_control','final_domain_control',
                              'tile23_context','tile24_context')}
    result,receipt=passed('carrand_large_owner_pass_rows_verified_v1')
    cfg['inputs']['pass_rows_verified']=result['result']['control']
    cfg['execution']=dict(template['execution'])
    cfg['execution']['prerequisites']=[dict(stage='original_global_pass_rows_independently_reproduced',
        receipt=receipt,control=result['result']['control'])]
    cfg['worker_module']='export_carrand_large_owner_pass_donors_v1'
    cfg['worker_source']=ref(T+'export_carrand_large_owner_pass_donors_v1.py')
    cfg['algorithm_signature']='carrand-large-owner-original-global-pass-donors-v1'
    deps=read(template['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in ('export_carrand_large_owner_pass_donors_v1.py',
                 'prepare_carrand_large_owner_pass_donors_v1.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[key] for key in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',tiles=(23,24)))


if __name__=='__main__':main()
