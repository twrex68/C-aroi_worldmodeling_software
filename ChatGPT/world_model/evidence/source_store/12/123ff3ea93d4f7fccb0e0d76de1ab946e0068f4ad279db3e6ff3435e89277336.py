"""Bind original whole-feature inventory and all retained raw-noise providers."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy
held('growth_spatial_v1');cfg=read(P+'carrand_growth_spatial_measurements_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
r,rr=passed('carrand_growth_spatial_measurements_v1');cfg['inputs']['contexts_verified']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='spatial_measurement',receipt=rr,control=r['result']['control']))
cfg['inputs']['global_groups']=ref(E+'carrand_global_pass_donors_v1.work/CARRAND_GLOBAL_POSTPASS_UPLAND_GROUPS_v1.json')
providers=[]
for folder in sorted((ROOT/E).glob('*noise*.work')):
    for path in sorted(folder.glob('*.json')):
        d=read(path.relative_to(ROOT).as_posix())
        if d.get('passed') and all(k in d for k in ('spec','native_bbox','payload','driver_mean','driver_std','driver_moment_dtype')):
            if d['spec']['id'] in ('fjord25','fjord8','fjord60','upland12','upland4','family12','family6','family3','familyk16','familyk8','familyk4'):
                providers.append(dict(id=d['spec']['id'],native_bbox=d['native_bbox'],control=ref(path.relative_to(ROOT).as_posix()),payload=d['payload']))
inventory=E+'carrand_growth_noise_providers_v1.json';save(inventory,dict(providers=providers,scope='Saved original noise metadata only; exact recipe/moments/array reuse must still be checked.'))
cfg['inputs'].update(noise_inventory=ref(inventory),requirements_adaptation=ref(E+'carrand_growth_requirements_adaptation_v1.json'))
sources={r['path']:r for r in deps['sources']}
for name in ('stage_carrand_growth_requirements_v1','inspect_carrand_growth_requirements_v1','prepare_carrand_growth_requirements_v1'):sources[T+name+'.py']=ref(T+name+'.py')
stem='carrand_growth_driver_requirements_v1';deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module='inspect_carrand_growth_requirements_v1',worker_source=ref(T+'inspect_carrand_growth_requirements_v1.py'))
validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',noise_providers=len(providers)))
