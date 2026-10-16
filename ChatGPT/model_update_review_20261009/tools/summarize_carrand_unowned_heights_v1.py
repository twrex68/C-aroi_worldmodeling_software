"""Record verified unowned prepared-height coverage and explicit conflicts."""
import json
from prepare_carrand_region143_context_v3 import E,read,passed
from carrand_durable_metadata_v1 import save

a,ar=passed('carrand_unowned_height_context_v1');v,vr=passed('carrand_unowned_height_context_v1_verified')
d=read(a['result']['control']['path']);p=read(v['result']['control']['path'])
assert p['passed'] and all(p['checks'].values()) and p['inputs']['candidate']==a['result']['control']
assert p['counts']==d['counts'] and p['maximum_finite_height_difference_m']==d['maximum_finite_height_difference_m']
rows=[r for r in d['regions'] if r.get('field_disagreements') and (any(r['field_disagreements'].values()) or r['protection_disagreements'] or r['presence_disagreements'])]
result=dict(passed=True,candidate=a['result']['control'],verification=v['result']['control'],payload=d['payload'],candidate_receipt=ar,verification_receipt=vr,
    counts=d['counts'],maximum_finite_height_difference_m=d['maximum_finite_height_difference_m'],
    conflicting_region_observations=rows,checks=len(p['checks']),build_seconds=a['seconds'],verification_seconds=v['seconds'],
    peak_memory_bytes=max(a['accounting']['reported_peak_job_memory_bytes'],v['accounting']['reported_peak_job_memory_bytes']),
    complete_numeric_context=False,unowned_evolved_heights_complete=False,whole_fits_complete=False,terrain_changed=False,
    next='Diagnose any exact overlap conflicts from retained providers; use only independently verified identical held starts as potential original raw context. Resolve uncovered source/preparation and movable evolved heights, preserve finite ordered original fitting dependencies, then assemble terminal raw surfaces and complete numerical fitting state.')
save(E+'carrand_unowned_height_context_summary_v1.json',result)
shown={k:value for k,value in result.items() if k!='conflicting_region_observations'}
shown['conflicting_regions']=[r['initial_region'] for r in rows]
print(json.dumps(shown,indent=2))
