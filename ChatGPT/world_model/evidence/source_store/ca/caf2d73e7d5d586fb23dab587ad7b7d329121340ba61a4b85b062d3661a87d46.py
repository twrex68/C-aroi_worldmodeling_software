"""Bind geometry and each full resampling phase to59 actual native preparations."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

STAGES=('geometry','start','k','d','u','acc','rounding','verify')
MODULES=dict(start='build_carrand_fit_region_fine_start_v4',rounding='verify_carrand_fit_region_return_rounding_v2',verify='verify_carrand_fit_region_fine_grid_v5')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=STAGES);a=ap.parse_args()
    held('texture_working_growth_v1')
    if a.stage=='geometry':
        cfg=read(P+'carrand_texture_preparation_verified_v2.json')
        r,rr=passed('carrand_texture_preparation_verified_v2');cfg['inputs']['preparation_batch']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='additional_native_preparation',receipt=rr,control=r['result']['control']))
        base=read(P+'carrand_fit_region_121_geometry_v1.json')
        for k in ('registration','geometry_source','memory_witness'):cfg['inputs'][k]=base['inputs'][k]
        module='measure_carrand_texture_geometry_v1';extras=(module,'measure_carrand_fit_region_geometry_v2')
        stem='carrand_texture_geometry_v1'
    else:
        cfg=read(P+'carrand_texture_geometry_v1.json');base=read(P+'carrand_fit_region_121_fine_verified_v3.json')
        cfg['stage']=a.stage;regional=MODULES.get(a.stage,'build_carrand_fit_region_fine_parameters_v1')
        cfg['region_worker_module']=regional;cfg['region_worker']=ref(T+regional+'.py')
        jobs=[('geometry_batch','carrand_texture_geometry_v1'),('dry_outlet_proof','saral_driver_dry_outlets_verified_v1')]
        if a.stage!='start':jobs.append(('fine_start_batch','carrand_texture_fine_start_v1'))
        if a.stage=='verify':jobs.append(('return_rounding_batch','carrand_texture_fine_rounding_v1'))
        for key,job in jobs:
            r,rr=passed(job);cfg['inputs'][key]=r['result']['control']
            cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
        if a.stage=='verify':
            cfg['parameters']=[]
            for field in ('k','d','u','acc'):
                r,rr=passed('carrand_texture_fine_'+field+'_v1')
                cfg['parameters'].append(dict(receipt=rr,control=r['result']['control']))
                cfg['execution']['prerequisites'].append(dict(stage='fine_'+field,receipt=rr,control=r['result']['control']))
        module='run_carrand_texture_fine_v1';extras=(module,regional);stem='carrand_texture_fine_'+a.stage+'_v1'
    cfg['inputs'].update(boundary_hold=ref(CHAIN+'HOLD_texture_working_growth_v1.json'),boundary_ack=ref(CHAIN+'ACK_texture_working_growth_v1.json'))
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for r in read(base['inputs']['provenance_dependencies']['path'])['sources']:
        if r['path'] in sources:assert sources[r['path']]==r,r['path']
        sources[r['path']]=r
    for name in (*extras,'prepare_carrand_texture_fine_sources_v1','prepare_carrand_texture_fine_v1'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(stage=a.stage,profile=P+stem+'.json'))
if __name__=='__main__':main()
