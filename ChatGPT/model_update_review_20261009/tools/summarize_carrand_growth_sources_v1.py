"""Record verified source completion and the exact work still outstanding."""
import json
from prepare_carrand_region143_context_v3 import E,read,ref,passed
from carrand_durable_metadata_v1 import save
stems=['carrand_growth_source_plans_v2','carrand_growth_source_plans_verified_v2']+['carrand_growth_source_part_%03d_v2'%i for i in range(1,27)]+['carrand_growth_source_batch_%02d_verified_v1'%i for i in (1,2,3)]+['carrand_growth_sources_complete_v1']
jobs=[passed(stem) for stem in stems];docs=[read(j[0]['result']['control']['path']) for j in jobs]
assert all(d['passed'] and all(d['checks'].values()) for d in docs)
c=docs[-1];s=dict(passed=True,candidate=jobs[0][0]['result']['control'],source_plan_verified=jobs[1][0]['result']['control'],verification=jobs[-1][0]['result']['control'],
    jobs=[dict(stem=stem,receipt=j[1],control=j[0]['result']['control']) for stem,j in zip(stems,jobs)],counts=c['counts'],held_pass_regions=c['held_pass_regions'],
    independent_checks=len(docs[1]['checks'])+c['counts']['independent_source_checks']+len(c['checks']),
    total_successful_numeric_seconds=sum(j[0]['seconds'] for j in jobs),peak_memory_bytes=max(j[0]['accounting']['reported_peak_job_memory_bytes'] for j in jobs),
    exported_source_array_bytes=sum(d['array_bytes'] for d in docs[2:28]),verification_schedule=ref(E+'carrand_growth_source_verification_schedule_v1.json'),
    setup_issue_and_fix=ref(E+'carrand_growth_source_profile_repair_v2.json'),failed_numeric_attempts=0,
    complete_numeric_source_serialized=True,new_erosion_admitted=False,actual_growth_component_closure=False,full_driver_prepared=False,whole_fits_complete=False,
    next='Carry verified pass19 effects and reconstruct original21/22 effects where needed, close actual source/physical/post-saddle components, then complete original transient preparation/global operands and bounded erosion admission for computation-only contexts. Preserve the existing126 target regions/7098556 cells; complete current four terminal schedules and whole fitting before terrain joins, review plates and hydrology.')
save(E+'carrand_growth_sources_summary_v1.json',s)
print(json.dumps({k:v for k,v in s.items() if k!='jobs'},indent=2))
