"""Summarize the completed missing-source coverage and retained schema fix."""
import json
from prepare_carrand_region143_context_v3 import E,read,ref,passed
from carrand_durable_metadata_v1 import save

a,ar=passed('carrand_uncovered_source_columns_v1');v,vr=passed('carrand_uncovered_source_columns_v1_verified')
c=read(a['result']['control']['path']);p=read(v['result']['control']['path'])
assert p['passed'] and all(p['checks'].values()) and p['inputs']['candidate']==a['result']['control'] and p['counts']==c['counts']
plan,pr=passed('carrand_uncovered_source_plan_v1');pd=read(plan['result']['control']['path'])
jobs=[plan,a,v];rows=[];checks=0;source_bytes=0
for part in c['parts']:
    stem='carrand_uncovered_source_part_%03d_v2'%part['part'];r,rr=passed(stem);vv,vrr=passed(stem+'_verified')
    d=read(r['result']['control']['path']);proof=read(vv['result']['control']['path']);assert proof['passed'] and all(proof['checks'].values())
    jobs.extend([r,vv]);checks+=len(proof['checks']);source_bytes+=sum(t['payload']['bytes'] for t in d['tiles'])
    rows.append(dict(part=part['part'],candidate=r['result']['control'],verification=vv['result']['control'],candidate_receipt=rr,verification_receipt=vrr,
        export_seconds=r['seconds'],verification_seconds=vv['seconds'],checks=len(proof['checks'])))
result=dict(passed=True,candidate=a['result']['control'],verification=v['result']['control'],candidate_receipt=ar,verification_receipt=vr,
    plan=plan['result']['control'],plan_receipt=pr,payload=c['payload'],parts=rows,counts=c['counts'],source_classes=c['source_classes'],
    raw_domain_groups=c['raw_domain_groups'],held_pass_contacts=c['held_pass_contacts'],previously_covered_active_groups=pd['active_groups'],
    paired_export_cells=pd['total_export_cells'],paired_source_bytes=source_bytes,paired_physical_checks=checks,collection_checks=len(p['checks']),
    successful_numeric_jobs=len(jobs),total_successful_numeric_seconds=sum(r['seconds'] for r in jobs),
    peak_memory_bytes=max(r['accounting']['reported_peak_job_memory_bytes'] for r in jobs),
    failed_export=ref(E+'carrand_uncovered_source_part_001_v1.json'),reference_schema_fix=ref(E+'carrand_source_reference_schema_fix_v1.json'),
    source_coverage_complete=True,prepared_coverage_complete=False,complete_numeric_context=False,whole_fits_complete=False,terrain_changed=False,
    next='Use verified60-column source vectors and all155 paired patch contexts for the923611 formerly uncovered coordinates. Incorporate already verified pass19 state for the16640 affected coordinates; preserve original casts. Complete transient preparation/global operands and finite ordered/evolved-state resolution for source-domain cells and the earlier85257 active unowned cells. No extra erosion is admitted solely from a source-domain count. Continue four terminal owned schedules/returns, whole fitting, integrated terrain and hydrology.')
save(E+'carrand_uncovered_source_summary_v1.json',result)
print(json.dumps({k:v for k,v in result.items() if k not in ('parts','previously_covered_active_groups','raw_domain_groups')},indent=2))
