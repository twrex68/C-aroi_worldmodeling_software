#!/usr/bin/env bash
# Agent M: driver v36 (= v35 + agent_K's output-neutral hunks, rebased by the coordinator) -- one job at a time.
#  KG: the resume null on v36 (the archived tiles, flags off) and the rebuild on v36 from a FRESH copy of the archived tiles;
#  KE / KT: the reference plan (candidate field) and the rebuild plan (the v22 field) with --plan-only (no tiles run).
S="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_M"
SW="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_M"
A="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/archive_s12_20260925"
D=l3_mountain_lem_v36.py
memwait() {
  while :; do
    free=$(wmic OS get FreePhysicalMemory | tr -dc '0-9\n' | grep -v '^$' | head -1)
    [ "${free:-0}" -ge 15000000 ] && break
    echo "$(date +%H:%M:%S) waiting: free ${free} kB"; sleep 60
  done
  echo "$(date +%H:%M:%S) free ${free} kB"
}
step() { name="$1"; shift; memwait; echo "$(date +%H:%M:%S) START $name"; bash "$S/run_stageD.sh" "$@" > "$S/logs/stageD_$name.log" 2>&1; echo "$(date +%H:%M:%S) END $name exit $? $(tail -1 "$S/logs/stageD_$name.log")"; }
# KG
KGC="../intermediates/rf1/uplift_field_20260929_v1_karas_guran"; KGN="$SW/stageC/pin_v22_inv3_karas_guran"
if [ ! -d "$S/stageD/work_rebuild_kg_v36/karas_guran" ]; then
  mkdir -p "$S/stageD/work_rebuild_kg_v36/karas_guran" && cp "$A/_work_rollout_karas_guran/karas_guran/"tile_[0-9][0-9][0-9][0-9].npz "$S/stageD/work_rebuild_kg_v36/karas_guran/"
  echo "copied $(ls "$S/stageD/work_rebuild_kg_v36/karas_guran" | wc -l) KG tiles"
fi
[ -d "$S/stageD/null_v36_kg" ] || step null_v36_kg $D karas_guran "$KGC" "$SW/stageD/null_v36_kg" "$SW/stageD/work_null_kg/karas_guran" agentM_null_v36_kg
[ -d "$S/stageD/rebuild_v36_kg" ] || step rebuild_v36_kg $D karas_guran "$KGN" "$SW/stageD/rebuild_v36_kg" "$SW/stageD/work_rebuild_kg_v36/karas_guran" agentM_rebuild_v36_kg --sig-field-as "$KGC" --tile-plan "$SW/stageD/plan_rebuild_v36_karas_guran.json" --tile-plan-ref "$SW/stageD/plan_ref_karas_guran.json"
# KE / KT plans
KEC="../intermediates/rf1/uplift_field_20260927_v1_kethara"; KEN="$SW/stageC/pin_v22_inv3_kethara"
KTC="../intermediates/rf1/uplift_field_20260927_v1_kal_torith"; KTN="$SW/stageC/pin_v22_inv3_kal_torith"
mkdir -p "$S/stageD/plan_work_dummy"
[ -f "$S/stageD/plan_ref_kethara.json" ] || step plan_ref_ke $D kethara "$KEC" "$SW/stageD/NOOUT_ke" "$SW/stageD/plan_work_dummy/kethara" agentM_plan_ref_ke --tile-plan "$SW/stageD/plan_ref_kethara.json" --plan-only
[ -f "$S/stageD/plan_new_kethara.json" ] || step plan_new_ke $D kethara "$KEN" "$SW/stageD/NOOUT_ke" "$SW/stageD/plan_work_dummy/kethara" agentM_plan_new_ke --sig-field-as "$KEC" --tile-plan "$SW/stageD/plan_new_kethara.json" --tile-plan-ref "$SW/stageD/plan_ref_kethara.json" --plan-only
[ -f "$S/stageD/plan_ref_kal_torith.json" ] || step plan_ref_kt $D kal_torith "$KTC" "$SW/stageD/NOOUT_kt" "$SW/stageD/plan_work_dummy/kal_torith" agentM_plan_ref_kt --tile-plan "$SW/stageD/plan_ref_kal_torith.json" --plan-only
[ -f "$S/stageD/plan_new_kal_torith.json" ] || step plan_new_kt $D kal_torith "$KTN" "$SW/stageD/NOOUT_kt" "$SW/stageD/plan_work_dummy/kal_torith" agentM_plan_new_kt --sig-field-as "$KTC" --tile-plan "$SW/stageD/plan_new_kal_torith.json" --tile-plan-ref "$SW/stageD/plan_ref_kal_torith.json" --plan-only
echo "$(date +%H:%M:%S) ALL DONE"
