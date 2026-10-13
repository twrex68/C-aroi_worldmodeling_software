"""Continue the stopped context batch only after physical-pocket verification."""
import argparse
import copy
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['parts','verify']);args=ap.parse_args()
    repair,rr=passed('carrand_pocket_bed_verified_v1')
    check=read(repair['result']['control']['path']);assert check['checks']['previous_context_parts_and_source_spatially_unchanged']
    source,sr=passed('carrand_fit_region_143_source_verified_v1');plan,pr=passed('carrand_fit_region_143_preparation_support_v2')
    if args.stage=='parts':
        base=read(P+'carrand_fit_region_143_context_part_03_v2.json');module='export_carrand_preparation_context_v2'
        names=[('carrand_fit_region_143_context_part_%02d_v3'%i,i) for i in (3,4,5)]
    else:
        base=read(P+'carrand_fit_region_012_context_verified_v1.json');module='verify_carrand_fit_region_context_v2'
        names=[('carrand_fit_region_143_context_verified_v1',None)]
    deps=read(base['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for n in (module+'.py','carrand_fit_region_context_reader_v2.py','carrand_saral_terrain_reader_v14.py','launch_carrand_scoped_worker_v5.py'):
        sources[T+n]=ref(T+n)
    deps['sources']=[sources[k] for k in sorted(sources)]
    execution=read(P+'carrand_fit_region_143_context_part_03_v2.json')['execution']
    execution['policy']=ref(P+'carrand_northern_execution_policy_v4.json')
    execution['prerequisites'].append(dict(stage='pocket_repair',receipt=rr,control=repair['result']['control']))
    for name,part in names:
        cfg=copy.deepcopy(base);cfg.update(execution=execution,worker_module=module,worker_source=ref(T+module+'.py'))
        cfg['inputs'].update(plan=plan['result']['control'],pocket_verification=repair['result']['control'],terrain=ref(P+'carrand_saral_terrain_v17.json'))
        if part is not None:cfg['part']=part
        else:
            cfg['inputs']['regional_source']=source['result']['control']
            cfg['inputs']['held_passes']=ref(E+'carrand_held_pass_support_v1.work/CARRAND_HELD_PASS_SUPPORT_v1.json')
            for key,suffix in [('saddle_application','saddles_applied'),('saddle_verified','saddles_verified'),('held_geometry','saddle_geometry')]:
                r,_=passed('carrand_fit_region_143_'+suffix+'_v1');cfg['inputs'][key]=r['result']['control']
            cfg['parts']=[]
            for i in range(1,6):
                r,ir=passed('carrand_fit_region_143_context_part_%02d_v%d'%(i,2 if i<3 else 3))
                cfg['parts'].append(dict(receipt=ir,control=r['result']['control']))
        save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
        validate_policy(cfg);save(P+name+'.json',cfg)
    print([n for n,_ in names])


if __name__=='__main__':main()
