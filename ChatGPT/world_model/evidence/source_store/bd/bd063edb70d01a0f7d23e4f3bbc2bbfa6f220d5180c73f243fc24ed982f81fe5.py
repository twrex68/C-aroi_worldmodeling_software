"""Prepare actual row-upsampled branch; native branch remains separately required."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy
STAGES=('start','k','d','u','acc','rounding','verify')
MODULES=dict(start='build_carrand_fit_region_fine_start_v4',rounding='verify_carrand_fit_region_return_rounding_v2',verify='verify_carrand_fit_region_fine_grid_v5')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=STAGES);a=ap.parse_args();held('growth_working_v1')
    cfg=read(P+'carrand_growth_working_geometry_v1.json');base=read(P+'carrand_fit_region_121_fine_verified_v3.json')
    br,rr=passed('carrand_growth_working_branches_v1');views=read(br['result']['control']['path'])['views']
    cfg['inputs']['geometry_batch']=views['rows_up'];cfg['inputs']['working_branch_split']=br['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='actual_working_branch_split',receipt=rr,control=br['result']['control']))
    jobs=[('dry_outlet_proof','saral_driver_dry_outlets_verified_v1')]
    if a.stage!='start':jobs.append(('fine_start_batch','carrand_growth_rows_fine_start_v1'))
    if a.stage=='verify':jobs.append(('return_rounding_batch','carrand_growth_rows_fine_rounding_v1'))
    for key,stem in jobs:
        r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
    if a.stage=='verify':
        cfg['parameters']=[]
        for field in ('k','d','u','acc'):
            r,rr=passed('carrand_growth_rows_fine_'+field+'_v1');cfg['parameters'].append(dict(receipt=rr,control=r['result']['control']));cfg['execution']['prerequisites'].append(dict(stage='fine_'+field,receipt=rr,control=r['result']['control']))
    regional=MODULES.get(a.stage,'build_carrand_fit_region_fine_parameters_v1');module='run_carrand_growth_rows_fine_v1'
    cfg.update(stage=a.stage,region_worker_module=regional,region_worker=ref(T+regional+'.py'),worker_module=module,worker_source=ref(T+module+'.py'))
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for r in read(base['inputs']['provenance_dependencies']['path'])['sources']:
        if r['path'] in sources:assert sources[r['path']]==r
        sources[r['path']]=r
    for name in (regional,module,'prepare_carrand_growth_rows_fine_v1','stage_carrand_growth_rows_fine_v1','split_carrand_growth_working_branches_v1'):sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)];stem='carrand_growth_rows_fine_'+a.stage+'_v1';save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
if __name__=='__main__':main()
