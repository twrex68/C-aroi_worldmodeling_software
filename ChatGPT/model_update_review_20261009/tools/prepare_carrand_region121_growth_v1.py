"""First full Region121 growth, exact recovery and immutable continuation."""
import argparse
import ast
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from prepare_carrand_region121_donors_v1 import derive
from launch_carrand_scoped_worker_v5 import validate_policy

DRIVER='ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py'


def setup():
    derive('grow_carrand_fit_region_step_v2.py','grow_carrand_fit_region_step_v3.py',[
        ('from carrand_native_return_v1 import original_return','from carrand_native_return_v1 import original_return\nfrom carrand_growth_bank_checks_v1 import load_bank_mask,fixed_bank_checks'),
        ('    params={}','    bank=load_bank_mask(control)\n    assert not (bank&(own|outlets)).any()\n    params={}'),
        ('    returned,operator=original_return(current,', '    checks.update(fixed_bank_checks(current,z,own,outlets,bank))\n    returned,operator=original_return(current,'),
        ("'CARRAND_FIT_REGION_GROWTH_STEP_v2.json'", "'CARRAND_FIT_REGION_GROWTH_STEP_v3.json'"),
        ('        model_cells=current.size,','        fixed_bank_cells=int(bank.sum()),model_cells=current.size,')])
    derive('verify_carrand_fit_region_recovery_v2.py','verify_carrand_fit_region_recovery_v3.py',[
        ('from carrand_native_return_v1 import original_return','from carrand_native_return_v1 import original_return\nfrom carrand_growth_bank_checks_v1 import load_bank_mask,fixed_bank_checks'),
        ('    returned,operator=original_return(expected,', "    checks.update(fixed_bank_checks(expected,z,own,outlets,namespace['bank']))\n    returned,operator=original_return(expected,"),
        ("'CARRAND_FIT_REGION_RECOVERY_VERIFIED_v2.json'", "'CARRAND_FIT_REGION_RECOVERY_VERIFIED_v3.json'"),
        ('        model_cells=expected.size,', "        fixed_bank_cells=int(namespace['bank'].sum()),model_cells=expected.size,")])
    derive('grow_carrand_fit_region_segment_v2.py','grow_carrand_fit_region_segment_v3.py',[
        ('from carrand_native_return_v1 import original_return','from carrand_native_return_v1 import original_return\nfrom carrand_growth_bank_checks_v1 import load_bank_mask,fixed_bank_checks'),
        ('    returned,operator=original_return(current,', "    checks.update(fixed_bank_checks(current,z,own,outlets,namespace['bank']))\n    returned,operator=original_return(current,"),
        ("'CARRAND_FIT_REGION_GROWTH_SEGMENT_v2.json'", "'CARRAND_FIT_REGION_GROWTH_SEGMENT_v3.json'"),
        ("        journal_signature=commit['signature'],model_cells=current.size,", "        fixed_bank_cells=int(namespace['bank'].sum()),journal_signature=commit['signature'],model_cells=current.size,")])


def gate(stage,stem):
    r,rr=passed(stem);return dict(stage=stage,receipt=rr,control=r['result']['control'])


def prepare(args):
    cfg=read(P+'carrand_fit_region_143_growth_step_v2.json')
    bindings=[('source','native_source','carrand_region121_source_extended_v1'),
        ('source_verified','source_verified','carrand_region121_source_extended_verified_v1'),
        ('preparation','driver_preparation','carrand_fit_region_121_preparation_verified_v1'),
        ('fine_grid','resampling','carrand_fit_region_121_fine_verified_v3'),
        ('native_geometry','geometry','carrand_fit_region_121_geometry_v1'),
        ('fine_start','fine_start','carrand_fit_region_121_fine_start_v3'),
        ('return_rounding','rounded_return','carrand_fit_region_121_return_rounding_v3'),
        ('checkpoint_proof','checkpoint','carrand_floor_recovery_verified_v1'),
        ('dry_outlet_proof','dry_outlet_proof','saral_driver_dry_outlets_verified_v1')]
    cfg['execution'].update(policy=ref(P+'carrand_northern_execution_policy_v4.json'),phase='recovery' if args.stage=='recovery' else 'growth',prerequisites=[])
    for key,stage,stem in bindings:
        g=gate(stage,stem);cfg['inputs'][key]=g['control'];cfg['execution']['prerequisites'].append(g)
    cfg['inputs']['regional_source']=cfg['inputs']['source'];cfg['inputs']['driver']=ref(DRIVER)
    signature_refs=[cfg['inputs'][k] for k in ('fine_grid','engine','driver')]+[ref(T+n) for n in (
        'saral_driver_growth_state_v4.py','carrand_erosion_floor_v2.py','grow_carrand_fit_region_step_v3.py','carrand_growth_bank_checks_v1.py')]
    signature_refs.append(ref('v3_new_world/modeling/scripts/cearoi_erosion_v7.py'))
    cfg['algorithm_signature']='carrand-fit-region-121-fine-v1|'+'|'.join(r['sha256'] for r in signature_refs)
    module='grow_carrand_fit_region_step_v3';name='carrand_fit_region_121_growth_step_v1'
    if args.stage!='first':
        cfg['inputs']['original_worker']=ref(T+module+'.py')
        stem='carrand_fit_region_121_growth_step_v1' if args.stage=='recovery' else args.parent
        assert stem and '/' not in stem and not stem.endswith('.json')
        growth=gate('growth',stem);parent=read(growth['control']['path'])
        assert parent['algorithm_signature']==cfg['algorithm_signature'] and parent['initial_region']==121
        cfg['inputs']['previous_growth']=growth['control'];cfg['execution']['prerequisites'].append(growth)
        if args.stage=='recovery':module='verify_carrand_fit_region_recovery_v3';name='carrand_fit_region_121_recovery_verified_v1'
        else:
            assert args.step==parent['completed_steps']+1 and args.step<=parent['inherited_total_steps']==600
            proof=gate('segmentation','carrand_segments_verified_v2');recovery=gate('full_recovery','carrand_fit_region_121_recovery_verified_v1')
            cfg['execution']['prerequisites'] += [proof,recovery];cfg['inputs']['segment_proof']=proof['control'];cfg['target_step']=args.step
            module='grow_carrand_fit_region_segment_v3';name='carrand_fit_region_121_segment_%03d_v1'%args.step
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for path in [DRIVER]+[T+n for n in (module+'.py','grow_carrand_fit_region_step_v3.py','carrand_growth_bank_checks_v1.py',
        'carrand_segmented_growth_v2.py','saral_driver_controls_v2.py','prepare_carrand_region121_growth_v1.py')]:
        ast.parse((ROOT/path).read_text(encoding='utf-8-sig'));sources[path]=ref(path)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
    validate_policy(cfg);save(P+name+'.json',cfg);print(E+name+'.json')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['setup','first','recovery','segment']);p.add_argument('--step',type=int,default=2);p.add_argument('--parent');args=p.parse_args()
    setup() if args.stage=='setup' else prepare(args)
