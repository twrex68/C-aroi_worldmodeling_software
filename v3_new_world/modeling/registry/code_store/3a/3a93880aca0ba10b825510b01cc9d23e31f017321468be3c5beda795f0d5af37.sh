#!/usr/bin/env bash
# Agent M: after the v36 sequence (KT plans) ends -- one job at a time:
#  1. KE rebuild on v36 from the scratchpad's final refit tiles, tile 4's checkpoint REMOVED from the copy (a test of the
#     plan's "resumed although the bbox changed outside the dependency set": tile 4 is recomputed on the rebuilt field and
#     compared with the candidate's checkpoint); tile 31 re-rolls by the plan.
#  2. the Stage C jobs of jobs_stageC_2.txt (KT pin B; the v22 nulls).
S="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_M"
SW="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_M"
until grep -q "ALL DONE" "$S/logs/seq_stageD_v36.log"; do sleep 15; done
memwait() {
  while :; do
    free=$(wmic OS get FreePhysicalMemory | tr -dc '0-9\n' | grep -v '^$' | head -1)
    [ "${free:-0}" -ge 15000000 ] && break
    echo "$(date +%H:%M:%S) waiting: free ${free} kB"; sleep 60
  done
  echo "$(date +%H:%M:%S) free ${free} kB"
}
KEC="../intermediates/rf1/uplift_field_20260927_v1_kethara"; KEN="$SW/stageC/pin_v22_inv3_kethara"
if [ ! -d "$S/stageD/rebuild_v36_ke" ]; then
  memwait; echo "$(date +%H:%M:%S) START rebuild_v36_ke"
  bash "$S/run_stageD.sh" l3_mountain_lem_v36.py kethara "$KEN" "$SW/stageD/rebuild_v36_ke" "$SW/stageD/work_rebuild_ke/kethara" agentM_rebuild_v36_ke \
    --sig-field-as "$KEC" --tile-plan "$SW/stageD/plan_rebuild_v36_kethara.json" --tile-plan-ref "$SW/stageD/plan_ref_kethara.json" > "$S/logs/stageD_rebuild_v36_ke.log" 2>&1
  echo "$(date +%H:%M:%S) END rebuild_v36_ke exit $? $(tail -1 "$S/logs/stageD_rebuild_v36_ke.log")"
fi
rmdir "$S/stageC/null_v22_karas_guran" "$S/stageC/null_v22_kal_torith" "$S/stageC/null_v22_kethara" 2>/dev/null
bash "$S/seq_stageC.sh" "$S/jobs_stageC_2.txt"
echo "$(date +%H:%M:%S) ALL DONE"
