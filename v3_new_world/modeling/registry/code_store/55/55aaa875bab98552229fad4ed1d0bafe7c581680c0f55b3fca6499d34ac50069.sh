#!/usr/bin/env bash
# Agent M: the Karas Guran Stage D proof, one job at a time (memory checked before each).
#  1. v35 --plan-only on the CANDIDATE field -> the reference plan (no tiles run)
#  2. v35 flags OFF on the candidate field, the archived tiles copied (work_null_kg): the resume null (== the candidate)
#  3. v35 on the rebuilt field (pin_v22_inv3_karas_guran) + --sig-field-as <candidate field> + --tile-plan-ref, the
#     archived tiles copied (work_rebuild_kg): only the tiles whose inputs changed re-run
S="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_M"
SW="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_M"
CF="../intermediates/rf1/uplift_field_20260929_v1_karas_guran"
NF="$SW/stageC/pin_v22_inv3_karas_guran"
memwait() {
  while :; do
    free=$(wmic OS get FreePhysicalMemory | tr -dc '0-9\n' | grep -v '^$' | head -1)
    [ "${free:-0}" -ge 15000000 ] && break
    echo "$(date +%H:%M:%S) waiting: free ${free} kB"; sleep 60
  done
  echo "$(date +%H:%M:%S) free ${free} kB"
}
step() { name="$1"; shift; memwait; echo "$(date +%H:%M:%S) START $name"; bash "$S/run_stageD.sh" "$@" > "$S/logs/stageD_$name.log" 2>&1; echo "$(date +%H:%M:%S) END $name exit $? $(tail -1 "$S/logs/stageD_$name.log")"; }
[ -f "$S/stageD/plan_ref_karas_guran.json" ] || step plan_ref_kg l3_mountain_lem_v35.py karas_guran "$CF" "$SW/stageD/plan_ref_kg_NOOUT" "$SW/stageD/work_null_kg/karas_guran" agentM_plan_ref_kg --tile-plan "$SW/stageD/plan_ref_karas_guran.json" --plan-only
[ -d "$S/stageD/null_v35_kg" ] || step null_v35_kg l3_mountain_lem_v35.py karas_guran "$CF" "$SW/stageD/null_v35_kg" "$SW/stageD/work_null_kg/karas_guran" agentM_null_v35_kg
[ -d "$S/stageD/rebuild_v35_kg" ] || step rebuild_v35_kg l3_mountain_lem_v35.py karas_guran "$NF" "$SW/stageD/rebuild_v35_kg" "$SW/stageD/work_rebuild_kg/karas_guran" agentM_rebuild_v35_kg --sig-field-as "$CF" --tile-plan "$SW/stageD/plan_rebuild_karas_guran.json" --tile-plan-ref "$SW/stageD/plan_ref_karas_guran.json"
echo "$(date +%H:%M:%S) ALL DONE"
