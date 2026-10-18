"""Pin full-sheet family noise references and the active tile-24 branch inventory."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_bounded_job_v1 import ROOT
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_owner24_family_noise_v1'
    for suffix in ('.json','_dependencies.json'):
        if (ROOT/(P+stem+suffix)).exists():raise FileExistsError(P+stem+suffix)
    inventory,inventory_receipt=passed('carrand_large_owner_pregrowth_inventory_v1')
    context,context_receipt=passed('carrand_general_owner24_context_v2')
    template=read(P+'carrand_general_owner24_noise_v1.json')
    cfg=dict(template)
    cfg['inputs']={key:value for key,value in template['inputs'].items()
                   if key in ('runtime_probe','tile_verified')}
    cfg['inputs']['branch_inventory']=inventory['result']['control']
    cfg['inputs']['tile24_context']=context['result']['control']
    for scale in (12,6,3):
        cfg['inputs'][f'family{scale}']=ref(
            E+f'carrand_fit_region_143_noise_family{scale}_v2.work/CARRAND_FIT_REGION_NOISE_v2.json')
    cfg['execution']=dict(template['execution'])
    cfg['execution']['prerequisites']=[
        dict(stage='large_owner_branch_inventory',receipt=inventory_receipt,
             control=inventory['result']['control']),
        dict(stage='owner24_current_context',receipt=context_receipt,
             control=context['result']['control'])]
    cfg['worker_module']='export_carrand_owner24_family_noise_v1'
    cfg['worker_source']=ref(T+'export_carrand_owner24_family_noise_v1.py')
    cfg['algorithm_signature']='carrand-owner24-full-sheet-family-noise-v1'
    deps=read(template['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in ('export_carrand_owner24_family_noise_v1.py',
                 'prepare_carrand_owner24_family_noise_v1.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[key] for key in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',tile=24,fields=('family12','family6','family3')))


if __name__=='__main__':main()
