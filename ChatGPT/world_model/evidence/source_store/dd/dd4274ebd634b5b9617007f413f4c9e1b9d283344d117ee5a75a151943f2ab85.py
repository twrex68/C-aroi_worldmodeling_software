"""Pin current source, global pass/noise/donor proofs for post-pass state."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_bounded_job_v1 import ROOT
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_large_owner_postpass_v1'
    for suffix in ('.json','_dependencies.json'):
        if (ROOT/(P+stem+suffix)).exists():raise FileExistsError(P+stem+suffix)
    template=read(P+'carrand_large_owner_pass_rows_v1.json')
    cfg=dict(template)
    cfg['inputs']={key:value for key,value in template['inputs'].items()
                   if key in ('runtime_probe','full_native_control','driver_source',
                              'sheet_geometry_source','tile23_context','tile24_context')}
    prereqs=[]
    for key,stem_prior in (
        ('pass_rows_control','carrand_large_owner_pass_rows_v1'),
        ('pass_donors_control','carrand_large_owner_pass_donors_v1'),
        ('branch_inventory','carrand_large_owner_pregrowth_inventory_v2'),
        ('tile23_noise','carrand_general_owner23_noise_v1'),
        ('tile24_noise','carrand_general_owner24_noise_v1')):
        result,receipt=passed(stem_prior)
        control=result['result']['control']
        cfg['inputs'][key]=control
        prereqs.append(dict(stage=key,receipt=receipt,control=control))
    for key,stem_prior in (
        ('pass_rows_verified','carrand_large_owner_pass_rows_verified_v1'),
        ('pass_donors_verified','carrand_large_owner_pass_donors_verified_v1'),
        ('noise_pair_verified','carrand_general_owner_noise_pair_verified_v1')):
        result,receipt=passed(stem_prior)
        control=result['result']['control']
        cfg['inputs'][key]=control
        prereqs.append(dict(stage=key,receipt=receipt,control=control))
    cfg['execution']=dict(template['execution'])
    cfg['execution']['prerequisites']=prereqs
    cfg['worker_module']='build_carrand_large_owner_postpass_v1'
    cfg['worker_source']=ref(T+'build_carrand_large_owner_postpass_v1.py')
    cfg['algorithm_signature']='carrand-large-owner-exact-original-postpass-v1'
    deps=read(template['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in ('build_carrand_large_owner_postpass_v1.py',
                 'prepare_carrand_large_owner_postpass_v1.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[key] for key in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',tiles=(23,24)))


if __name__=='__main__':main()
