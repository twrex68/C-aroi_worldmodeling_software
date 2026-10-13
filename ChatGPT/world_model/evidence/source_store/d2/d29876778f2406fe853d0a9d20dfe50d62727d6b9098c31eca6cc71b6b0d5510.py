"""Bind the complete actual-preparation inventory to immutable source evidence."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_prepared_fit_membership_v2'
    cfg=read(P+'carrand_small_region_007_full_c050_v2.json')
    dependencies=read(cfg['inputs']['provenance_dependencies']['path'])
    runtime=cfg['inputs']['runtime_probe']
    cfg['inputs']={'runtime_probe':runtime}
    cfg['execution']['phase']='preparation';cfg['execution']['prerequisites']=[]
    cfg['preparations']=[]
    for key,name in (('native_source','carrand_remaining_numeric_sources_verified_v1'),
                     ('geometry','carrand_remaining_geometry_v1'),
                     ('fit_support','carrand_full_fit_support_v1'),
                     ('growth_dependencies','carrand_fit_growth_dependencies_v1'),
                     ('small_preparations','carrand_remaining_preparation_verified_v2')):
        r,rr=passed(name);cfg['inputs'][key]=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
    for region,name in ((4,'carrand_native_preparation_verified_v1'),
                        (12,'carrand_fit_region_012_preparation_verified_v1'),
                        (121,'carrand_fit_region_121_preparation_verified_v1'),
                        (143,'carrand_fit_region_143_preparation_verified_v2')):
        r,rr=passed(name);d=read(r['result']['control']['path'])
        cfg['preparations'].append(dict(initial_region=region,control=r['result']['control'],receipt=rr,
            source=d['inputs'].get('regional_source',d['inputs'].get('source'))))
        cfg['execution']['prerequisites'].append(dict(stage='prepared_region_%03d'%region,receipt=rr,control=r['result']['control']))
    small=read(cfg['inputs']['small_preparations']['path'])
    for row in small['regions']:
        d=read(row['control']['path'])
        cfg['preparations'].append(dict(initial_region=row['initial_region'],control=row['control'],source=d['inputs']['regional_source']))
    assert len(cfg['preparations'])==67
    cfg['inputs']['boundary_hold']=ref(E+'carrand_small_growth_chain_v1/HOLD_carrand_prepared_membership_v1.json')
    cfg['inputs']['boundary_ack']=ref(E+'carrand_small_growth_chain_v1/ACK_carrand_prepared_membership_v1.json')
    cfg['worker_module']='inspect_carrand_prepared_fit_membership_v1';cfg['worker_source']=ref(T+cfg['worker_module']+'.py')
    sources={r['path']:r for r in dependencies['sources']}
    for name in ('inspect_carrand_prepared_fit_membership_v1.py','prepare_carrand_prepared_fit_membership_v1.py','prepare_carrand_prepared_fit_membership_v2.py'):
        sources[T+name]=ref(T+name)
    dependencies['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',dependencies)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':main()
