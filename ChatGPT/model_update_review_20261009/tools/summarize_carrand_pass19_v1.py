"""Summarize complete original pass19 reconstruction and retained-record coverage."""
import json
from prepare_carrand_region143_context_v3 import E,read,ref,passed
from carrand_durable_metadata_v1 import save

stems=['carrand_pass19_source_exports_v1','carrand_pass19_source_verified_v2','carrand_pass19_geometry_v2','carrand_pass19_donors_v1',
    *['carrand_pass19_noise_'+k+'_v1' for k in ('start12','start6','start3','rim6')],
    'carrand_pass19_saddles_applied_v1','carrand_pass19_saddles_verified_v1','carrand_postfit_pass_records_v2','carrand_postfit_pass_records_verified_v2']
jobs=[];docs={}
for stem in stems:
    r,rr=passed(stem);d=read(r['result']['control']['path']);assert d['passed'] and all(d['checks'].values())
    docs[stem]=d;jobs.append(dict(stem=stem,receipt=rr,control=r['result']['control'],checks=len(d['checks']),seconds=r['seconds'],
        peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
a=docs['carrand_postfit_pass_records_v2'];v=docs['carrand_postfit_pass_records_verified_v2'];source=docs['carrand_pass19_source_verified_v2']
app=docs['carrand_pass19_saddles_applied_v1'];donor=docs['carrand_pass19_donors_v1']
assert v['records']==20 and v['shaped']==11 and not v['missing_current_support_labels']
assert v['checks']['every_previous_record_and_payload_byte_retained'] and v['checks']['all_refined_envelope_pass_records_present']
assert app['counts']['post_saddle_selected']==0 and app['source_context_only']
result=dict(passed=True,jobs=jobs,candidate=jobs[-2]['control'],verification=jobs[-1]['control'],payload=a['payload'],
    candidate_receipt=jobs[-2]['receipt'],verification_receipt=jobs[-1]['receipt'],
    original_pass_records=20,shaped_records=11,required_pass_ids=[r['global_label'] for r in v['pass_contacts']],missing_required_pass_records=[],
    refined_height_support_cells=v['current_support_cells'],source_bbox=source['native_bbox'],source_cells=source['complete_source_cells'],
    source_fields=len(source['fields']),source_checks=len(source['checks']),pass19_state_counts=app['counts'],
    donor_queries=donor['donor_queries'],minimum_omitted_donor_clearance_pixels=donor['minimum_omitted_clearance_pixels'],
    minimum_alternate_clearance_pixels=donor['minimum_alternate_clearance_pixels'],record_payload_fields=len(a['fields']),record_checks=len(v['checks']),
    total_successful_numeric_seconds=sum(r['seconds'] for r in jobs),peak_memory_bytes=max(r['peak_memory_bytes'] for r in jobs),
    failed_source_verifier=ref(E+'carrand_pass19_source_verified_v1.json'),
    profile_identity_fix=ref(E+'carrand_pass19_profile_identity_fix_v1.json'),stage_name_fix=ref(E+'carrand_pass19_stage_name_fix_v1.json'),
    context_ownership_adapter=ref(E+'carrand_pass19_context_ownership_adapter_v1.json'),record_extension=ref(E+'carrand_pass19_record_extension_v1.json'),
    previous_records_byte_exact=True,pass_records_cover_refined_height_envelope=True,new_erosion_admitted=False,
    complete_numeric_context=False,complete_all_operator_closure=False,terrain_changed=False,whole_fits_complete=False,
    next='Pass19 is no longer a missing record. Resolve remaining unowned height/source context and actual finite ordered dependencies; then complete raw schedules/native returns, assemble full numerical state and qualify/execute original whole fitting. Retain separate water identities, physical controls, full normalized noise and existing checkpoints.')
save(E+'carrand_pass19_complete_summary_v1.json',result)
print(json.dumps({k:val for k,val in result.items() if k not in ('jobs','pass19_state_counts')},indent=2))
