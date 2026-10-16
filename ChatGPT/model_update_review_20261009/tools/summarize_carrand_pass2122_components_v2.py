"""Prefer the strengthened omitted-source guard while retaining earlier evidence."""
import json
from prepare_carrand_region143_context_v3 import E,read,ref,passed
from carrand_durable_metadata_v1 import save
prior=E+'carrand_pass2122_components_summary_v1.json';s=read(prior)
r,rr=passed('carrand_growth_postsaddle_sources_verified_v2');v=read(r['result']['control']['path'])
assert v['passed'] and all(v['checks'].values()) and v['counts']==s['counts']
assert v['payload']['sha256']==s['component_witness']['sha256'] and v['payload']['bytes']==s['component_witness']['bytes']
clearances=[x['omitted_source_clearance_cells'] for x in v['regions'] if x['omitted_source_clearance_cells'] is not None]
assert len(clearances)==52 and min(clearances)>5
s.update(previous_summary=ref(prior),verification=r['result']['control'],component_witness=v['payload'],component_checks=len(v['checks']),minimum_omitted_source_clearance_cells=min(clearances),boundary_proof_strengthening=ref(E+'carrand_growth_component_boundary_proof_v2.json'),component_witness_arrays_unchanged=True)
s['jobs'].append(dict(stem='carrand_growth_postsaddle_sources_verified_v2',receipt=rr,control=r['result']['control']))
s['total_successful_numeric_seconds']+=r['seconds'];s['peak_memory_bytes']=max(s['peak_memory_bytes'],r['accounting']['reported_peak_job_memory_bytes'])
save(E+'carrand_pass2122_components_summary_v2.json',s)
print(json.dumps({k:v for k,v in s.items() if k not in ('jobs','source_regions_with_pass_support')},indent=2))
