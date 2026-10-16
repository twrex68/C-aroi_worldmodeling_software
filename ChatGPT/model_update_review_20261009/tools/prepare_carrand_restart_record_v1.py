"""Revise the unexecuted delivery writer for the observed controller loss."""
import ast
import os
from prepare_carrand_region143_context_v3 import ROOT,T

source=(ROOT/T/'record_carrand_texture_dependencies_v1.py').read_text(encoding='utf-8')
def replace(old,new):
    global source
    assert old in source,old
    source=source.replace(old,new)

replace('from carrand_controller_identity_v1 import held','from carrand_process_identity_v2 import process_identity')
replace("held('texture_dependencies_v1')",'''launch_path=E+'carrand_continuation_chain_v3_launch.json'
launch=read(launch_path);live=process_identity(launch['controller_pid'])
assert live['live'] and live['creation_filetime']==launch['creation_filetime']
chain=E+'carrand_continuation_chain_v3/'
assert not (ROOT/chain/'RUN_RELEASE.json').exists() and not list((ROOT/chain).glob('JOB_*'))
recovery,recovery_ref=passed('carrand_boundary_recovery_v1')
recovery_control=read(recovery['result']['control']['path'])
assert recovery_control['ready_to_continue'] and recovery_control['asset_count']==5654
small_proof=read(E+'carrand_incremental_native_returns_v3_verified.work/CARRAND_NATIVE_RETURNS_VERIFIED_v3.json')
assert len(small_proof['combined_regions'])==63 and small_proof['combined_native_owned_cells']==687724''')
replace("'The unchanged larger-region queue resumes before Region121 step145 after delivery. Whole fitting, carving, terrain joins, hydrology, representative reuse and author review remain.'",
        "'Controller21780 is absent after an acknowledged idle boundary. Recovery revalidated all5654 assets and four journals. Replacement controller21708 resumes at Region121 step145 after delivery. Whole fitting, carving, terrain joins, hydrology, representative reuse and author review remain.'")
replace("'After final delivery/commit release only HOLD_texture_dependencies_v1, continuing the unchanged large-region queue at Region121 step145. '",
        "'After final delivery/commit publish RUN_RELEASE for the exact chainv3 START, continuing the unchanged large-region queue at Region121 step145. Retain the dead chainv2 hold without release. '")
replace("save(P+'carrand_system_contract_v114.json',new)",'''new['controller_recovery_v114']=dict(interruption=ref(E+'carrand_controller_interruption_v3.json'),
    recovery_receipt=recovery_ref,recovery=recovery['result']['control'],plan=ref(P+'carrand_continuation_plan_v3.json'),
    controller_launch=ref(launch_path),controller_start=ref(chain+'START.json'),controller_pid=launch['controller_pid'],
    creation_filetime=launch['creation_filetime'],initial_release_pending=True,
    expected_delivery=E+'carrand_boundary_delivery_v1.json',remaining_large_jobs=1566,
    previous_controller_absent=True,cause_unknown=True,numerical_job_interrupted=False,
    asset_count=5654,original_inputs=2,all_four_journals_exact=True,numerical_recipe_changed=False)
save(P+'carrand_system_contract_v114.json',new)''')
replace("'The delivery snapshot holds controller 21780 before Region 121 step 145; its matching release record governs continuation.'",
        "'After loss of the previous idle controller, all 5,654 saved assets and four journals passed recovery. Replacement controller 21708 waits at the chain v3 initial gate before Region 121 step 145; its RUN_RELEASE record governs continuation.'")
replace("'**Runtime follow-up:** Contract v114 / SI-294. Controller 21780, FILETIME 134363945879720415. '",
        "'**Runtime follow-up:** Contract v114 / SI-294. Replacement controller 21708, FILETIME 134366516296682302. '")
replace("'ACK_texture_dependencies_v1 binds Region 121 step 145 with no active worker; release after final delivery/commit. '",
        "'Old controller 21780 is absent; its last ACK was before Region 121 step 145 with no active worker. Bounded recovery passed; chain v3 waits for final delivery/commit and RUN_RELEASE. Cause and exit time are unknown. '")
replace('The preceding goal turn was progress: contract113, catalogue61, estimatev6 and local commits preserved verified raw/post-saddle contexts and resumed the larger queue at Region121 step131. This turn changes authoritative state by closing every measured spatial dependency and retaining all original preparation-noise operands for59 additional regions.',
        'Contract113, catalogue61 and local commits preserved the earlier context milestone and resumed growth at Region121 step131. The following interrupted turn made further progress: every measured spatial dependency and all original preparation-noise operands for59 additional regions were saved, but its final documentation/commit were not executed. This16October delivery records those completed results after fresh recovery checks.')
replace('Final metadata delivery and local commit precede release of only HOLD_texture_dependencies_v1, then actual worker continuation is checked.',
        'On16October, native process identity and enumeration showed controller21780 absent and no numerical Python worker. Its109 starts all have109 passed results; its last acknowledged boundary was before Region121 step145. There is no partial next-step output. The exit cause and time are unknown; no reboot is inferred. Bounded recovery rehashed every5,654 catalogued asset and both original inputs, checked309 source pins and parsed source ASTs, recovered all four exact journals and finite float64 states, and confirmed unchanged schedules and fresh next paths. The3 historical zero-filled setup files remain retained and excluded as valid JSON. The replacement controller differs only in plan, evidence-chain and preflight paths; numerical workers and policy are unchanged. Recovery passed in25.105seconds with zero active processes afterward. Replacement controller21708 / FILETIME134366516296682302 was launched hidden at its initial gate. Final metadata delivery and local commit precede RUN_RELEASE for chainv3; the dead chainv2 hold remains historical. Actual worker continuation is then checked.')
replace('## 13 October: additional texture preparation inputs complete','## 16 October: additional inputs delivered and idle-controller recovery')
replace("'corrected fresh v2 attempts passed and all evidence is retained. Controller21780 is held before Region121 step145 until final delivery/commit, '",
        "'corrected fresh v2 attempts passed and all evidence is retained. Controller21780 is absent after an acknowledged idle boundary; cause unknown. Recovery checked all5654 assets and four journals. Replacement21708 waits before Region121 step145 until final delivery/commit, '")
replace("'then RELEASE_texture_dependencies_v1 resumes its unchanged large queue. Policyv4, data retention and stop-on-fault remain unchanged.\\n'",
        "'then chainv3 RUN_RELEASE resumes its unchanged large queue. Old chainv2 hold is retained. Policyv4, data retention and stop-on-fault remain unchanged.\\n'")
replace("'Original small queue complete; delivery hold before Region121 step145, release record governs continuation.'",
        "'Original small queue complete. Old idle controller absent; replacement chainv3 initial gate before Region121 step145. Release record governs continuation.'")
replace("'Cooperative delivery hold before Region121 step145. All59 input dependencies closed; metadata and preservation passed. Release record governs continuation.'",
        "'Controller loss observed16October at prior idle boundary. All59 inputs saved; all5654 assets and four growth journals revalidated. Replacement chainv3 waits before step145; exact RUN_RELEASE governs continuation. Time since the last checkpoint is not compute progress.'")
replace("estimate['current_evidence']=[ack_path,P+'carrand_system_contract_v114.json',controls['carrand_texture_dependencies_closed_v1']['path']]",
        "estimate['current_evidence']=[chain+'START.json',P+'carrand_system_contract_v114.json',recovery_ref['path'],controls['carrand_texture_dependencies_closed_v1']['path']]")
replace("save(E+'carrand_completion_estimate_20261013_v7.json',estimate)","save(E+'carrand_completion_estimate_20261016_v1.json',estimate)")
ast.parse(source)
with (ROOT/T/'record_carrand_texture_dependencies_v2.py').open('xb') as f:
    f.write(source.encode('utf-8'));f.flush();os.fsync(f.fileno())
print('Prepared current recovery-aware contract114 writer; no document or contract written yet.')
