"""ri16 setup: write the request, the author's approval and the round control, once.

Author 2026-11-16 (D-26), in reply to "Release one real inland comparison (one attempt, one review layout,
16 GiB job)?": "Yes, release it". Identities of the frame, controls, support, interface and measurements
are those of the last approved inland request (ib14/NEXT_ROUND_PLAN.json) and are rechecked here by hash.
The shared ledger is not written by this script; the close charges it.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
D=Path(__file__).resolve().parent;R=D.parents[3]
sys.path.insert(0,str(R/'ChatGPT'))
from world_model.district_carver import network_stage_budget,REAL_NETWORK_FORMS
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2);f.write('\n')
old=read(D.parent/'ib14/NEXT_ROUND_PLAN.json')
keep=('metric_frame','main_cells','chart_shape','chart_cells','profile','controls','interface_verification','scalar_measurements','measurement_verification','terrain','support')
for k in keep[4:]:assert sha(R/old[k]['path'])==old[k]['sha256'],k
assert old['main_cells']==11864181 and old['chart_cells']==12306987
relief=30.131328581968866                                  # conditioned 1 km relief target for this seed (il14 preflight); rechecked in preflight.py
release=dict(real_unit_v3_network_form_only=True,main_cells=11864181,chart_cells=12306987,exact_author_approved_request_required=True,
    unchanged_default_component_max_cells=262144,unchanged_default_chart_max_cells=1048576,legacy_real_unit_v1_stays_held=True,full_lp_production_stays_held=True)
request=dict(schema='network-form-full-run-proposal-v1',world='cearoi',
    scope='One inland LP-E024 engineering comparison of the floors-follow plains form; not whole LP, not marine terrain, not accepted terrain.',
    **{k:old[k] for k in keep},**network_stage_budget([old['metric_frame']['H'],old['metric_frame']['W']]),requested_guard_amendment=release,
    recipe=dict(seed=20261112,context_taper_m=1000.0,connectivity=dict(method='network_first_form',form=REAL_NETWORK_FORMS[0],
        raise_relief_factor=2.0,max_lower_m=1.55*relief)),
    recipe_notes=['Seed and context taper as every earlier inland attempt.','Raise limit twice the 1 km relief target (author D-9).',
        'Lower limit 1.55 times the relief target, the value of the nf15 fixture runs; in this form only trunks and pit repair go below the coarse surface.',
        'Form settings are fixed in producer v150 (author D-19 to D-23, D-25).'],
    worker_memory_bytes=17179869184,require_available_host_memory_bytes=25769803776,min_free_disk_bytes=68719476736,cpu_count=4,numerical_threads=1,
    generation_wall_seconds=900,generation_logical_output_cap_bytes=1400000000,automatic_retries=0,replacement_layout=False,
    known_before_launch=['The fixed 1 km collar is the frame edge.','About 15 percent of the frame is a high block where the plains form is not the right district module (nf15 probe_r56).',
        'A trunk cut into the coarse surface keeps a bank as high as its cut.','The constructor may refuse; a refusal uses the attempt.'],
    pass_conditions=['Fixed heights, ports and the registered anchor exact.','Every cell drains to a port by strict descent on the saved heights.',
        'Raise and lower limits obeyed.','Reference ranges reported as they fall; morphology is judged on the one review layout by the author.'],
    failure_action='Retain outputs, account actual use and stop. No automatic retry.',
    source_geometry_input=False,earth_patch_inputs=False,complete_sea_connection=False,scientific_acceptance=False,novelty_qualified=False,execution_authorized=False)
save(D/'REQUEST.json',request);stamp=datetime.now(timezone.utc).isoformat()
approval=dict(schema='inland-50m-author-approval-v1',author_verbatim='Yes, release it',written_utc=stamp,
    approval_context='Reply to the question "Release one real inland comparison (one attempt, one review layout, 16 GiB job)?" put by Claude on 16 November (decision 17).',
    request=dict(path=(D/'REQUEST.json').relative_to(R).as_posix(),sha256=sha(D/'REQUEST.json')),execution_authorized=True,scope_release=release,
    full_suite_required_before_constructor=True,added_terrain_attempts=1,added_layouts=1,added_owned_seconds=0,added_output_bytes=0,
    storage_note='The retained fields need 616,937,412 bytes; the shared ledger shows 240,144,779 output bytes remaining. Storage is asked separately and recorded in CONTROL.json.',
    scientific_acceptance=False,automatic_retries=0)
save(D/'APPROVAL.json',approval)
save(D/'CONTROL.json',dict(run_id='ri16',author=approval['author_verbatim'],written_utc=stamp,terrain_attempts_authorized=1,layouts_authorized=1,
    attempts_started=0,layouts_started=0,storage_released=False,storage_author_verbatim=None,memory_bytes=17179869184,jobs=[]))
print('request',approval['request']['sha256'],'raw bytes',request['raw_stage_bytes'])
