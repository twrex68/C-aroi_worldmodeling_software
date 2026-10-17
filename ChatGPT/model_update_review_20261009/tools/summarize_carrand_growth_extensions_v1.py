"""Bind exact extended source, saddle identity and renewed closure evidence."""
import json
from prepare_carrand_region143_context_v3 import E,read,passed
from carrand_durable_metadata_v1 import save
jobs=['carrand_growth_raw_contexts_v2','carrand_growth_raw_contexts_verified_v2','carrand_growth_expanded_saddles_v2','carrand_growth_expanded_saddles_verified_v2','carrand_growth_spatial_measurements_v2','carrand_growth_driver_requirements_v3']
rs={k:passed(k)[0] for k in jobs};cs={k:r['result']['control'] for k,r in rs.items()};ds={k:read(r['path']) for k,r in cs.items()}
raw=ds[jobs[0]];rv=ds[jobs[1]];pv=ds[jobs[3]];sp=ds[jobs[4]];req=ds[jobs[5]]
old,_=passed('carrand_growth_expanded_saddles_verified_v1');prior=read(old['result']['control']['path'])
assert pv['payload']['sha256']==prior['payload']['sha256'] and pv['payload']['bytes']==prior['payload']['bytes']
assert rv['context_cells']==11249003 and rv['owned_cells']==1374641 and pv['counts']['post_saddle_candidate_cells']==1377734
assert req['context_extensions']==[]
assert sp['unresolved_preparation_contexts']==[dict(initial_region=110,failed_checks=['actual_local_transient_upland_present'],missing_water_cells=0,missing_clock_cells=0)]
s=dict(passed=True,controls=cs,regions=52,context_cells=rv['context_cells'],raw_payload_bytes=raw['payload_bytes'],independent_source_checks=rv['regional_checks'],post_saddle_counts=pv['counts'],saddle_field_checks=pv['field_checks'],component_witness=pv['payload'],prior_component_witness=prior['payload'],component_witness_unchanged=True,geometry_bytes=sp['geometry_bytes'],whole_feature_extensions_remaining=req['context_extensions'],unresolved_local=sp['unresolved_preparation_contexts'],missing_noise_count=len(req['missing_noise_providers']),missing_noise=req['missing_noise_providers'],unresolved_water=req['unresolved_water_regions'],total_numeric_seconds=sum(r['seconds'] for r in rs.values()),peak_memory_bytes=max(r['accounting']['reported_peak_job_memory_bytes'] for r in rs.values()),global_class_density_equivalence_independently_proven=False,whole_group_statistics_independently_verified=False,full_driver_prepared=False,new_erosion_admitted=False)
save(E+'carrand_growth_extensions_summary_v1.json',s);print(json.dumps({k:v for k,v in s.items() if k not in ('controls','missing_noise')}))
