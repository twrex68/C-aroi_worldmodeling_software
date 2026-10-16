"""Summarize original pass-record reconstruction and spatial coverage proof."""
import json
from prepare_carrand_region143_context_v3 import E,read,passed
from carrand_durable_metadata_v1 import save

a,ar=passed('carrand_postfit_pass_records_v1');v,vr=passed('carrand_postfit_pass_records_verified_v1')
doc=read(a['result']['control']['path']);proof=read(v['result']['control']['path'])
assert proof['passed'] and proof['inputs']['candidate']==a['result']['control']
assert proof['independent_record_replay'] and all(proof['checks'].values())
assert proof['missing_current_support_labels']==[] and proof['current_component_texture_pass_coverage_complete']
result=dict(passed=True,candidate=a['result']['control'],verification=v['result']['control'],candidate_receipt=ar,verification_receipt=vr,
    payload=doc['payload'],plan=doc['plan'],records=proof['records'],shaped=proof['shaped'],skipped=proof['records']-proof['shaped'],
    global_labels=[r['global_label'] for r in doc['records']],
    shaped_global_labels=[r['global_label'] for r in doc['records'] if not r['metadata']['skip']],
    original_array_count=len(doc['fields']),current_support_cells=proof['current_support_cells'],
    current_contact_labels=[r['global_label'] for r in proof['pass_contacts']],
    missing_current_support_labels=[],checks=len(proof['checks']),replays=proof['replays'],
    build_seconds=a['seconds'],verify_seconds=v['seconds'],
    final_lone_neighborhood_coverage_verified=False,pass_fitting_complete=False,whole_fits_complete=False,
    next='Use the original record reader in original global order, retaining unmodified geometry, relative indices and frame coordinates. Establish lone read/write neighborhoods and ordered dependencies, genuine full prepared/held context, normalized lone-lowering noise, terminal raw surfaces and scope-adapter numerical qualification before whole fitting.',
    scope='Exact runtime input record reconstruction and current component/texture support closure. This does not apply post-growth pass fitting or prove final drainage.')
dest=E+'carrand_postfit_pass_records_summary_v1.json';save(dest,result)
print(json.dumps(result,indent=2))
