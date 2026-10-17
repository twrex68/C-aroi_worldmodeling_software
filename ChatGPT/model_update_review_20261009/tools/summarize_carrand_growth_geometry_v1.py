"""Summarize independent geometry/group and full-sheet stamp-mask evidence."""
from prepare_carrand_region143_context_v3 import ROOT,E,read,ref,passed
from carrand_durable_metadata_v1 import save
jobs=('carrand_growth_geometry_verified_v1','carrand_global_stamp_mask_verified_v1')
receipts={k:passed(k)[0] for k in jobs};controls={k:r['result']['control'] for k,r in receipts.items()}
geometry=read(controls[jobs[0]]['path']);stamps=read(controls[jobs[1]]['path'])
assert geometry['passed'] and stamps['passed'] and stamps['global_current_stamp_mask_equal_original']
s=dict(passed=True,controls=controls,regions=len(geometry['regions']),water_queries=geometry['water_queries'],plateau_clock_queries=geometry['plateau_clock_queries'],island_group_context_checks=geometry['island_group_context_checks'],independent_regional_checks=sum(len(r['checks']) for r in geometry['regions']),all_original_stamp_cells_tested=stamps['all_original_stamp_cells_tested'],class_counts=stamps['class_counts'],island_stamp_overlap_cells=stamps['island_stamp_overlap_cells'],whole_group_maxima_verified=True,nearest_donor_geometry_verified=True,global_current_stamp_density_equivalence_verified=True,total_numeric_seconds=sum(r['seconds'] for r in receipts.values()),peak_memory_bytes=max(r['accounting']['reported_peak_job_memory_bytes'] for r in receipts.values()),full_driver_prepared=False,new_erosion_admitted=False)
save(E+'carrand_growth_geometry_summary_v1.json',s);print(s)
