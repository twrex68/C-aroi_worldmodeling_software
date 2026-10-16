"""Record conservative original-window closure and explicit unresolved precision."""
import json
from prepare_carrand_region143_context_v3 import E,read,ref,passed
from carrand_durable_metadata_v1 import save

a,ar=passed('carrand_lone_spatial_dependencies_v1');v,vr=passed('carrand_lone_spatial_dependencies_verified_v2')
doc=read(a['result']['control']['path']);proof=read(v['result']['control']['path'])
assert proof['passed'] and proof['inputs']['candidate']==a['result']['control'] and all(proof['checks'].values())
result=dict(passed=True,candidate=a['result']['control'],verification=v['result']['control'],candidate_receipt=ar,verification_receipt=vr,
    payload=doc['payload'],failed_verifier=ref(E+'carrand_lone_spatial_dependencies_verified_v1.json'),
    signature_fix=ref(E+'carrand_lone_verifier_signature_fix_v1.json'),
    global_lones=proof['global_lones'],initial_selected_lones=len(doc['initial_selected_lones']),selected_lones=len(doc['selected_lones']),
    added_lones=doc['added_lones'],selected_passes=doc['selected_passes'],missing_pass_records=doc['missing_pass_records'],
    counts=doc['counts'],additional_touched_stamp_component_counts={k:len(v) for k,v in doc['additional_touched_stamp_components'].items()},
    additional_touched_stamp_components=doc['additional_touched_stamp_components'],potential_additional_upland_groups=doc['potential_additional_upland_groups'],
    checks=len(proof['checks']),build_seconds=a['seconds'],verification_seconds=v['seconds'],
    source_prefixes=proof['original_geometry_prefixes'],complete_numeric_context=False,complete_all_operator_closure=False,
    terrain_changed=False,whole_fits_complete=False,
    next='Refine the conservative rectangular dependency envelope with the original eligible write masks and true read stencils before admitting additional erosion or whole-component/group fitting. Retain real held/unowned prepared context, global ordering and normalized lowering noise. Whole numerical fitting remains unperformed.',
    scope='Verified conservative geometry bounds and directed-graph fixed point, not proof that every newly touched rectangular-context cell can affect final terrain or requires new erosion. All additional operator/source dependencies remain explicit.')
dest=E+'carrand_lone_spatial_dependencies_summary_v1.json';save(dest,result)
shown={k:v for k,v in result.items() if k not in ('additional_touched_stamp_components','source_prefixes')}
print(json.dumps(shown,indent=2))
