"""Pin verified native source and corrected branch inventory for global maxima."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_bounded_job_v1 import ROOT
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_owner24_island_u_v1'
    for suffix in ('.json','_dependencies.json'):
        if (ROOT/(P+stem+suffix)).exists():raise FileExistsError(P+stem+suffix)
    inventory,receipt=passed('carrand_large_owner_pregrowth_inventory_v2')
    template=read(P+'carrand_large_owner_pass_rows_v1.json')
    cfg=dict(template)
    cfg['inputs']={key:value for key,value in template['inputs'].items()
                   if key in ('runtime_probe','full_native_control','final_domain_control',
                              'tile24_context')}
    cfg['inputs']['branch_inventory']=inventory['result']['control']
    cfg['execution']=dict(template['execution'])
    cfg['execution']['prerequisites']=[dict(stage='corrected_buffered_branch_inventory',
        receipt=receipt,control=inventory['result']['control'])]
    cfg['worker_module']='measure_carrand_owner24_island_u_v1'
    cfg['worker_source']=ref(T+'measure_carrand_owner24_island_u_v1.py')
    cfg['algorithm_signature']='carrand-owner24-original-global-island-u-v1'
    deps=read(template['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in ('measure_carrand_owner24_island_u_v1.py',
                 'prepare_carrand_owner24_island_u_v1.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[key] for key in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',groups=(25125,25129,25130,25136)))


if __name__=='__main__':main()
