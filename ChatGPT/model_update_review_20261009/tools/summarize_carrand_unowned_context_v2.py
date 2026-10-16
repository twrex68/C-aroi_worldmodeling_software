"""Bind exact observed heights and corrected original-domain semantics."""
import json
from prepare_carrand_region143_context_v3 import E,read,ref,passed
from carrand_durable_metadata_v1 import save

h=read(E+'carrand_unowned_height_context_summary_v1.json')
a,ar=passed('carrand_unowned_domain_v1');v,vr=passed('carrand_unowned_domain_v1_verified')
c=read(a['result']['control']['path']);p=read(v['result']['control']['path'])
assert p['passed'] and all(p['checks'].values()) and p['inputs']['candidate']==a['result']['control'] and p['counts']==c['counts']
assert c['counts']['prepared_covered_cells']==h['counts']['prepared_covered_cells']
assert not c['counts']['domain_conflict_cells'] and not h['counts']['any_height_conflict_cells']
result=dict(passed=True,height_summary=ref(E+'carrand_unowned_height_context_summary_v1.json'),candidate=a['result']['control'],
    verification=v['result']['control'],candidate_receipt=ar,verification_receipt=vr,payload=c['payload'],counts=c['counts'],
    height_checks=h['checks'],domain_checks=len(p['checks']),total_successful_numeric_seconds=h['build_seconds']+h['verification_seconds']+a['seconds']+v['seconds'],
    peak_memory_bytes=max(h['peak_memory_bytes'],a['accounting']['reported_peak_job_memory_bytes'],v['accounting']['reported_peak_job_memory_bytes']),
    terminology_correction=c['terminology_correction'],complete_numeric_context=False,whole_fits_complete=False,terrain_changed=False,new_erosion_admitted=False,
    next='Retain4,271,834 verified outside-domain prepared starts as original raw-context candidates. Resolve85,257 actual-domain unowned cells through finite ordered dependencies/evolved-state requirements, and923,611 uncovered cells through source/preparation/domain coverage. Do not substitute starts for active evolved heights. Complete remaining fitting operands, terminal owned raw returns, original whole fitting and later terrain/hydrology.')
save(E+'carrand_unowned_context_summary_v2.json',result)
print(json.dumps(result,indent=2))
