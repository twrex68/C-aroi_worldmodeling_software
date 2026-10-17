"""Record numerical progress and compare expanded topology to its prior witness."""
import json
from prepare_carrand_region143_context_v3 import P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
jobs=['carrand_growth_raw_contexts_v1','carrand_growth_raw_contexts_verified_v1','carrand_growth_expanded_saddles_v1','carrand_growth_expanded_saddles_verified_v1']
receipts={k:passed(k)[0] for k in jobs};controls={k:r['result']['control'] for k,r in receipts.items()}
docs={k:read(r['path']) for k,r in controls.items()}
raw=docs[jobs[0]];rv=docs[jobs[1]];post=docs[jobs[2]];pv=docs[jobs[3]]
old,_=passed('carrand_growth_postsaddle_sources_verified_v2');prior=read(old['result']['control']['path'])
assert pv['payload']['sha256']==prior['payload']['sha256'] and pv['payload']['bytes']==prior['payload']['bytes']
assert pv['counts']['post_saddle_candidate_cells']==1377734 and rv['owned_cells']==1374641 and rv['context_cells']==11206833
s=dict(passed=True,controls=controls,raw_counts=dict(regions=len(raw['regions']),context_cells=raw['context_cells'],initial_source_cells=raw['owned_cells'],payload_bytes=raw['payload_bytes'],independent_checks=rv['regional_checks']),post_saddle_counts=pv['counts'],field_checks=pv['field_checks'],checks=len(pv['checks']),component_witness=pv['payload'],prior_component_witness=prior['payload'],component_witness_bytes_unchanged=True,minimum_omitted_source_clearance_cells=min(r['omitted_source_clearance_cells'] for r in pv['regions']),held_pass_regions=[dict(initial_region=r['initial_region'],passes=r['held_pass_contacts']) for r in pv['regions'] if r['held_pass_contacts']],total_numeric_seconds=sum(r['seconds'] for r in receipts.values()),peak_memory_bytes=max(r['accounting']['reported_peak_job_memory_bytes'] for r in receipts.values()),full_driver_prepared=False,new_erosion_admitted=False,whole_fits_complete=False)
save(E+'carrand_growth_expanded_context_summary_v1.json',s);print(json.dumps(s))
