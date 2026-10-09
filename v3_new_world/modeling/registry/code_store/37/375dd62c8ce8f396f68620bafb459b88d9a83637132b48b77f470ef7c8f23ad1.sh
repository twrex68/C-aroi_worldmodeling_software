#!/usr/bin/env bash
# Agent M: driver v37 (= v36 + --tile-plan-splice) -- one job at a time, after the KE control.
#  KG: the resume null (flags off); the reference plan with group hashes; the rebuild with the splice (fresh archived tiles)
#  KE: the reference plan with group hashes; the rebuild with the splice (the scratchpad's final refit tiles, fresh copy)
#  KT: the reference plan with group hashes; the rebuild (pin A field) with the splice (the archived refit tiles, fresh copy)
S="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_M"
SW="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_M"
P="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad"
A="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/archive_s12_20260925"
D=l3_mountain_lem_v37.py
until grep -q "ALL DONE" "$S/logs/seq_ke_control.log" 2>/dev/null; do sleep 15; done
memwait() {
  while :; do
    free=$(wmic OS get FreePhysicalMemory | tr -dc '0-9\n' | grep -v '^$' | head -1)
    [ "${free:-0}" -ge 15000000 ] && break
    echo "$(date +%H:%M:%S) waiting: free ${free} kB"; sleep 60
  done
  echo "$(date +%H:%M:%S) free ${free} kB"
}
step() { name="$1"; shift; memwait; echo "$(date +%H:%M:%S) START $name"; bash "$S/run_stageD.sh" "$@" > "$S/logs/stageD_$name.log" 2>&1; echo "$(date +%H:%M:%S) END $name exit $? $(tail -1 "$S/logs/stageD_$name.log")"; }
copy() { [ -d "$2" ] || { mkdir -p "$2" && cp "$1"/tile_[0-9][0-9][0-9][0-9].npz "$2"/ && echo "copied $(ls "$2" | wc -l) tiles to $2"; }; }
KGC="../intermediates/rf1/uplift_field_20260929_v1_karas_guran"; KGN="$SW/stageC/pin_v22_inv3_karas_guran"
KEC="../intermediates/rf1/uplift_field_20260927_v1_kethara";     KEN="$SW/stageC/pin_v22_inv3_kethara"
KTC="../intermediates/rf1/uplift_field_20260927_v1_kal_torith";  KTN="$SW/stageC/pin_v22_inv3_kal_torith"
mkdir -p "$S/stageD/plan_work_dummy"
# KG
[ -d "$S/stageD/null_v37_kg" ] || step null_v37_kg $D karas_guran "$KGC" "$SW/stageD/null_v37_kg" "$SW/stageD/work_null_kg/karas_guran" agentM_null_v37_kg
[ -f "$S/stageD/plan_ref_v37_karas_guran.json" ] || step plan_ref_v37_kg $D karas_guran "$KGC" "$SW/stageD/NOOUT_kg" "$SW/stageD/plan_work_dummy/karas_guran" agentM_plan_ref_v37_kg --tile-plan "$SW/stageD/plan_ref_v37_karas_guran.json" --plan-only --tile-plan-splice
copy "$A/_work_rollout_karas_guran/karas_guran" "$S/stageD/work_v37_kg/karas_guran"
[ -d "$S/stageD/rebuild_v37_kg" ] || step rebuild_v37_kg $D karas_guran "$KGN" "$SW/stageD/rebuild_v37_kg" "$SW/stageD/work_v37_kg/karas_guran" agentM_rebuild_v37_kg --sig-field-as "$KGC" --tile-plan "$SW/stageD/plan_rebuild_v37_karas_guran.json" --tile-plan-ref "$SW/stageD/plan_ref_v37_karas_guran.json" --tile-plan-splice
# KE
[ -f "$S/stageD/plan_ref_v37_kethara.json" ] || step plan_ref_v37_ke $D kethara "$KEC" "$SW/stageD/NOOUT_ke" "$SW/stageD/plan_work_dummy/kethara" agentM_plan_ref_v37_ke --tile-plan "$SW/stageD/plan_ref_v37_kethara.json" --plan-only --tile-plan-splice
copy "$P/_work_refit_kethara/kethara" "$S/stageD/work_v37_ke/kethara"
[ -d "$S/stageD/rebuild_v37_ke" ] || step rebuild_v37_ke $D kethara "$KEN" "$SW/stageD/rebuild_v37_ke" "$SW/stageD/work_v37_ke/kethara" agentM_rebuild_v37_ke --sig-field-as "$KEC" --tile-plan "$SW/stageD/plan_rebuild_v37_kethara.json" --tile-plan-ref "$SW/stageD/plan_ref_v37_kethara.json" --tile-plan-splice
# KT
[ -f "$S/stageD/plan_ref_v37_kal_torith.json" ] || step plan_ref_v37_kt $D kal_torith "$KTC" "$SW/stageD/NOOUT_kt" "$SW/stageD/plan_work_dummy/kal_torith" agentM_plan_ref_v37_kt --tile-plan "$SW/stageD/plan_ref_v37_kal_torith.json" --plan-only --tile-plan-splice
copy "$A/_work_refit_kal_torith/kal_torith" "$S/stageD/work_v37_kt/kal_torith"
[ -d "$S/stageD/rebuild_v37_kt" ] || step rebuild_v37_kt $D kal_torith "$KTN" "$SW/stageD/rebuild_v37_kt" "$SW/stageD/work_v37_kt/kal_torith" agentM_rebuild_v37_kt --sig-field-as "$KTC" --tile-plan "$SW/stageD/plan_rebuild_v37_kal_torith.json" --tile-plan-ref "$SW/stageD/plan_ref_v37_kal_torith.json" --tile-plan-splice
echo "$(date +%H:%M:%S) ALL DONE"
