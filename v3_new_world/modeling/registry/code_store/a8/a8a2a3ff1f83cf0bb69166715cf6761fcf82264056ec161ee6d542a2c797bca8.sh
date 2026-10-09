#!/usr/bin/env bash
# Agent M: after seq_after_kt_plans.sh -- the Kal Torith rebuild on v36 (pin A field) from the archived refit tiles.
S="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_M"
SW="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_M"
A="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/archive_s12_20260925"
until grep -q "ALL DONE" "$S/logs/seq_after_kt_plans.log"; do sleep 15; done
while :; do
  free=$(wmic OS get FreePhysicalMemory | tr -dc '0-9\n' | grep -v '^$' | head -1)
  [ "${free:-0}" -ge 15000000 ] && break
  echo "$(date +%H:%M:%S) waiting: free ${free} kB"; sleep 60
done
if [ ! -d "$S/stageD/work_rebuild_kt/kal_torith" ]; then
  mkdir -p "$S/stageD/work_rebuild_kt/kal_torith" && cp "$A/_work_refit_kal_torith/kal_torith/"tile_[0-9][0-9][0-9][0-9].npz "$S/stageD/work_rebuild_kt/kal_torith/"
  echo "copied $(ls "$S/stageD/work_rebuild_kt/kal_torith" | wc -l) KT tiles"
fi
KTC="../intermediates/rf1/uplift_field_20260927_v1_kal_torith"; KTN="$SW/stageC/pin_v22_inv3_kal_torith"
if [ ! -d "$S/stageD/rebuild_v36_kt" ]; then
  echo "$(date +%H:%M:%S) START rebuild_v36_kt (free ${free} kB)"
  bash "$S/run_stageD.sh" l3_mountain_lem_v36.py kal_torith "$KTN" "$SW/stageD/rebuild_v36_kt" "$SW/stageD/work_rebuild_kt/kal_torith" agentM_rebuild_v36_kt \
    --sig-field-as "$KTC" --tile-plan "$SW/stageD/plan_rebuild_v36_kal_torith.json" --tile-plan-ref "$SW/stageD/plan_ref_kal_torith.json" > "$S/logs/stageD_rebuild_v36_kt.log" 2>&1
  echo "$(date +%H:%M:%S) END rebuild_v36_kt exit $? $(tail -1 "$S/logs/stageD_rebuild_v36_kt.log")"
fi
echo "$(date +%H:%M:%S) ALL DONE"
