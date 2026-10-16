"""Record joint saddle reconstruction and actual complete context components."""
import json
from prepare_carrand_region143_context_v3 import E,read,ref,passed
from carrand_durable_metadata_v1 import save
stems=['carrand_pass2122_source_exports_v1','carrand_pass2122_source_verified_v1','carrand_pass2122_geometry_v1','carrand_pass2122_donors_v1']+['carrand_pass2122_noise_'+k+'_v1' for k in ('start12','start6','start3','rim6')]+['carrand_pass2122_saddles_applied_v1','carrand_pass2122_saddles_verified_v1','carrand_postfit_pass_records_v3','carrand_postfit_pass_records_verified_v3','carrand_growth_postsaddle_sources_v1','carrand_growth_postsaddle_sources_verified_v1']
jobs=[passed(stem) for stem in stems];docs=[read(j[0]['result']['control']['path']) for j in jobs]
assert all(d['passed'] and all(d['checks'].values()) for d in docs)
joint=docs[8];records=docs[11];candidate=docs[12];verified=docs[13]
assert verified['counts']==candidate['counts'] and verified['inputs']['candidate']==jobs[12][0]['result']['control']
s=dict(passed=True,joint_application=jobs[8][0]['result']['control'],joint_verified=jobs[9][0]['result']['control'],all_pass_records=jobs[10][0]['result']['control'],all_pass_records_verified=jobs[11][0]['result']['control'],candidate=jobs[12][0]['result']['control'],verification=jobs[13][0]['result']['control'],component_witness=verified['payload'],counts=verified['counts'],joint_saddle_counts=joint['counts'],global_pass_candidates=records['records'],global_shaped_passes=records['shaped'],exact_complete_field_comparisons=verified['field_checks'],component_checks=len(verified['checks']),joint_source_checks=len(docs[1]['checks']),joint_saddle_checks=len(docs[9]['checks']),
    source_regions_with_pass_support=[dict(initial_region=r['initial_region'],contacts=r['held_pass_contacts'],counts=r['counts']) for r in candidate['regions'] if r['held_pass_contacts']],
    jobs=[dict(stem=stem,receipt=j[1],control=j[0]['result']['control']) for stem,j in zip(stems,jobs)],total_successful_numeric_seconds=sum(j[0]['seconds'] for j in jobs),peak_memory_bytes=max(j[0]['accounting']['reported_peak_job_memory_bytes'] for j in jobs),failed_numeric_attempts=0,
    source_saddle_phase_verified=True,actual_component_candidates_complete=True,new_erosion_admitted=False,full_driver_prepared=False,whole_fits_complete=False,
    next='Prepare complete original transient/native inputs for the verified computation-only components, including expanded finite context, full-sheet noise/statistics, nearest donors and whole stamp/group operands; then prove working grids/resources and admit required context erosion. Keep existing fitting targets fixed and continue current four terminal schedules, whole fitting, land/water joins, author plates and hydrology.')
save(E+'carrand_pass2122_components_summary_v1.json',s)
print(json.dumps({k:v for k,v in s.items() if k!='jobs'},indent=2))
