"""Bind current full-sheet stamp-mask equivalence proof."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_controller_identity_v2 import held,CHAIN
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy
state=held('growth_geometry_v1');cfg=read(P+'carrand_growth_geometry_verified_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
r,rr=passed('carrand_growth_geometry_verified_v1');cfg['inputs']['geometry_verified']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='independent_growth_geometry',receipt=rr,control=r['result']['control']))
names=['carrand_source_prefix_reader_v2.py','carrand_final_source_reader_v2.py','carrand_source_support_v2.py','carrand_native_land_priority_v1.py','carrand_native_land_priority_v2.py','export_carrand_preparation_context_v4.py','carrand_water_terrain_reader_v1.py','carrand_falls_terrain_reader_v1.py']+['carrand_saral_terrain_reader_v%d.py'%i for i in range(1,15)]
cfg['reviewed_sources']=[ref(T+n) for n in names]
module='verify_carrand_global_stamp_mask_v1';stem='carrand_global_stamp_mask_verified_v1';sources={r['path']:r for r in deps['sources']}
for n in names+[module+'.py','prepare_carrand_global_stamp_mask_v1.py']:sources[T+n]=ref(T+n)
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'));validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
