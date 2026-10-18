"""Pin original owner, pass and noise records for the corrected branch inventory."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_bounded_job_v1 import ROOT
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_large_owner_pregrowth_inventory_v2'
    for suffix in ('.json','_dependencies.json'):
        if (ROOT/(P+stem+suffix)).exists():raise FileExistsError(P+stem+suffix)
    template=read(P+'carrand_large_owner_pass_rows_verified_v1.json')
    cfg=dict(template)
    cfg['inputs']={key:value for key,value in template['inputs'].items()
                   if key in ('runtime_probe','tile23_context','tile24_context')}
    pass_result,pass_receipt=passed('carrand_large_owner_pass_rows_verified_v1')
    pass_control=pass_result['result']['control']
    cfg['inputs']['pass_rows_control']=pass_control
    prerequisites=[dict(stage='verified_global_pass_rows',receipt=pass_receipt,control=pass_control)]
    for tile in (23,24):
        noise_result,noise_receipt=passed(f'carrand_general_owner{tile}_noise_v1')
        noise_control=noise_result['result']['control']
        cfg['inputs'][f'tile{tile}_noise']=noise_control
        prerequisites.append(dict(stage=f'owner{tile}_six_seeded_noise_fields',
                                  receipt=noise_receipt,control=noise_control))
    cfg['execution']=dict(template['execution'])
    cfg['execution']['prerequisites']=prerequisites
    cfg['worker_module']='inventory_carrand_large_owner_pregrowth_v2'
    cfg['worker_source']=ref(T+'inventory_carrand_large_owner_pregrowth_v2.py')
    cfg['algorithm_signature']='carrand-large-owner-buffered-pregrowth-branch-inventory-v2'
    deps=read(template['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in ('inventory_carrand_large_owner_pregrowth_v2.py',
                 'prepare_carrand_large_owner_pregrowth_inventory_v2.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[key] for key in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',tiles=(23,24)))


if __name__=='__main__':main()
