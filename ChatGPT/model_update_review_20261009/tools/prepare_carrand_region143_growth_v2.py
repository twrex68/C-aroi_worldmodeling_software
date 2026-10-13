"""Build bounded first-step, read-only recovery and serial continuation jobs."""
import argparse
import ast
from prepare_carrand_region143_context_v3 import ROOT,read,ref,save,passed,P,E,T
from launch_carrand_scoped_worker_v5 import validate_policy


def gate(stage,stem):
    r,rr=passed(stem);return dict(stage=stage,receipt=rr,control=r['result']['control'])


def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['first','recovery','segment']);ap.add_argument('--step',type=int,default=2);ap.add_argument('--parent');args=ap.parse_args()
    first=args.stage=='first'
    cfg=read(P+('carrand_fit_region_012_growth_step_v1.json' if first else 'carrand_fit_region_143_growth_step_v2.json'))
    source=gate('native_source','carrand_fit_region_143_source_verified_v1');prep=gate('driver_preparation','carrand_fit_region_143_preparation_verified_v2')
    fine=gate('resampling','carrand_fit_region_143_fine_verified_v3');geo=gate('geometry','carrand_fit_region_143_geometry_v1')
    rounding=gate('rounded_return','carrand_fit_region_143_return_rounding_v3');checkpoint=gate('checkpoint','carrand_floor_recovery_verified_v1')
    cfg['execution'].update(policy=ref(P+'carrand_northern_execution_policy_v4.json'),phase='recovery' if args.stage=='recovery' else 'growth',
        prerequisites=[source,prep,fine,geo,rounding,checkpoint])
    cfg['inputs'].update(source=source['control'],regional_source=source['control'],preparation=prep['control'],fine_grid=fine['control'],native_geometry=geo['control'],
        fine_start=read(E+'carrand_fit_region_143_fine_start_v3.json')['result']['control'],return_rounding=rounding['control'])
    cfg['algorithm_signature']='carrand-fit-region-143-fine-v2|'+'|'.join([fine['control']['sha256'],cfg['inputs']['engine']['sha256'],
        ref(T+'saral_driver_growth_state_v4.py')['sha256'],ref(T+'carrand_erosion_floor_v2.py')['sha256'],ref('v3_new_world/modeling/scripts/cearoi_erosion_v7.py')['sha256']])
    module='grow_carrand_fit_region_step_v2';name='carrand_fit_region_143_growth_step_v2'
    if not first:
        cfg['inputs']['original_worker']=ref(T+module+'.py')
        stem='carrand_fit_region_143_growth_step_v2' if args.stage=='recovery' else args.parent
        assert stem and '/' not in stem and not stem.endswith('.json')
        growth=gate('growth',stem);parent=read(growth['control']['path'])
        assert parent['algorithm_signature']==cfg['algorithm_signature'] and parent['initial_region']==143
        cfg['inputs']['previous_growth']=growth['control'];cfg['execution']['prerequisites'].append(growth)
        if args.stage=='recovery':module='verify_carrand_fit_region_recovery_v2';name='carrand_fit_region_143_recovery_verified_v2'
        else:
            assert args.step==parent['completed_steps']+1 and args.step<=parent['inherited_total_steps']==600
            proof=gate('segmentation','carrand_segments_verified_v2');recovery=gate('full_recovery','carrand_fit_region_143_recovery_verified_v2')
            cfg['execution']['prerequisites'] += [proof,recovery];cfg['inputs']['segment_proof']=proof['control'];cfg['target_step']=args.step
            module='grow_carrand_fit_region_segment_v2';name='carrand_fit_region_143_segment_%03d_v2'%args.step
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for key in (module+'.py','grow_carrand_fit_region_step_v2.py','carrand_segmented_growth_v2.py','launch_carrand_scoped_worker_v5.py'):
        ast.parse((ROOT/T/key).read_text(encoding='utf-8-sig'));sources[T+key]=ref(T+key)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
    validate_policy(cfg);save(P+name+'.json',cfg);print(E+name+'.json')


if __name__=='__main__':main()
