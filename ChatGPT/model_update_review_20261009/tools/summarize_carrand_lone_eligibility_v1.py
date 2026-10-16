"""Save the independently verified narrower height dependency envelope."""
import json
from prepare_carrand_region143_context_v3 import E, read, passed
from carrand_durable_metadata_v1 import save

a,ar=passed('carrand_lone_lowering_eligibility_v1');v,vr=passed('carrand_lone_lowering_eligibility_v1_verified')
d=read(a['result']['control']['path']);p=read(v['result']['control']['path'])
assert p['passed'] and all(p['checks'].values()) and p['inputs']['candidate']==a['result']['control']
result=dict(passed=True,candidate=a['result']['control'],verification=v['result']['control'],candidate_receipt=ar,verification_receipt=vr,
    payload=d['payload'],checks=len(p['checks']),build_seconds=a['seconds'],verification_seconds=v['seconds'],
    selected_lones=len(d['selected_lones']),selected_lone_ids=d['selected_lones'],added_lones=d['added_lones'],
    selected_passes=d['selected_passes'],missing_pass_records=d['missing_pass_records'],counts=d['counts'],
    lowering_upper_cells=d['lowering_upper_cells'],owned_lowering_upper_check=p['owned_lowering_upper_check'],
    additional_touched_stamp_components=d['additional_touched_stamp_components'],potential_additional_upland_groups=d['potential_additional_upland_groups'],
    source_proof=p['original_source_proof'],complete_numeric_context=False,complete_all_operator_closure=False,
    terrain_changed=False,whole_fits_complete=False,additional_growth_admitted=False,
    next='Use this narrower conservative height envelope to inventory surviving numerical context and missing pass records. Preserve full cone/fill/ring reads, actual finite ordered interactions and full-sheet normalized lowering noise. Qualify complete numerical state before fitting or adding erosion.')
save(E+'carrand_lone_lowering_eligibility_summary_v1.json',result)
shown={k:val for k,val in result.items() if k not in ('selected_lone_ids','additional_touched_stamp_components','source_proof')}
shown['additional_component_counts']={k:len(val) for k,val in result['additional_touched_stamp_components'].items()}
print(json.dumps(shown,indent=2))
