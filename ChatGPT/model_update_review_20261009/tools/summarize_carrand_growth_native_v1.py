"""Summarize actual original native preparation and retained two-part outputs."""
from prepare_carrand_region143_context_v3 import E,read,ref,passed
from carrand_durable_metadata_v1 import save
jobs=('carrand_growth_preparation_inputs_v1','carrand_growth_native_part_1_v1','carrand_growth_native_part_2_v1','carrand_growth_native_verified_v1')
rs={k:passed(k)[0] for k in jobs};cs={k:r['result']['control'] for k,r in rs.items()};ds={k:read(r['path']) for k,r in cs.items()}
v=ds[jobs[-1]];assert v['passed'] and v['full_driver_prepared'] and len(v['regions'])==52
s=dict(passed=True,controls=cs,regions=52,owned_cells=sum(r['owned_cells'] for r in v['regions']),native_core_cells=sum(r['native_shape'][0]*r['native_shape'][1] for r in v['regions']),regional_checks=v['regional_checks'],primary_bytes=ds[jobs[1]]['output_array_bytes'],secondary_bytes=ds[jobs[2]]['output_array_bytes'],inherited_schedules=[dict(region=r['initial_region'],owned_cells=r['owned_cells'],steps=r['inherited_tile_steps'],upland_share=r['upland_share']) for r in v['regions']],source_table_fallback_verified=ds[jobs[0]]['original_table_fallback_mapping_verified'],initial_owned_cells=ds[jobs[0]]['initial_owned_cells'],total_numeric_seconds=sum(r['seconds'] for r in rs.values()),peak_memory_bytes=max(r['accounting']['reported_peak_job_memory_bytes'] for r in rs.values()),full_native_preparation_verified=True,working_grids_prepared=False,new_erosion_admitted=False,whole_fits_complete=False)
assert s['owned_cells']==1377734 and s['initial_owned_cells']==1374641
save(E+'carrand_growth_native_summary_v1.json',s);print({k:v for k,v in s.items() if k not in ('controls','inherited_schedules')})
