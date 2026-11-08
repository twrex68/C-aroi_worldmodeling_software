"""Pin full-sheet original pass geometry and the two large verified owners."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_bounded_job_v1 import ROOT
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_large_owner_pass_rows_v1'
    for suffix in ('.json','_dependencies.json'):
        if (ROOT/(P+stem+suffix)).exists():
            raise FileExistsError(P+stem+suffix)
    template=read(P+'carrand_final_growth_domain_v1.json')
    cfg=dict(template)
    cfg['inputs']={key:value for key,value in template['inputs'].items()
                   if key in ('runtime_probe','full_native_control','driver_source',
                              'sheet_geometry_source')}
    cfg['inputs']['final_domain_control']=ref(
        E+'carrand_final_growth_domain_v1.work/CARRAND_FINAL_GROWTH_DOMAIN_v1.json')
    prerequisites=[]
    for tile in (23,24):
        context_result,context_receipt=passed(f'carrand_general_owner{tile}_context_v2')
        verified_result,verified_receipt=passed(f'carrand_general_owner{tile}_verified_v2')
        context=context_result['result']['control']
        verified=verified_result['result']['control']
        cfg['inputs'][f'tile{tile}_context']=context
        prerequisites.extend((
            dict(stage=f'owner{tile}_context',receipt=context_receipt,control=context),
            dict(stage=f'owner{tile}_independent_check',receipt=verified_receipt,control=verified)))
    cfg['execution']=dict(template['execution'])
    cfg['execution']['prerequisites']=prerequisites
    cfg['worker_module']='export_carrand_large_owner_pass_rows_v1'
    cfg['worker_source']=ref(T+'export_carrand_large_owner_pass_rows_v1.py')
    cfg['algorithm_signature']='carrand-large-owner-original-global-pass-rows-v1'
    deps=read(template['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in ('export_carrand_large_owner_pass_rows_v1.py',
                 'prepare_carrand_large_owner_pass_rows_v1.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[key] for key in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',selected_rows=(16,19,20,21,22)))


if __name__=='__main__':main()
