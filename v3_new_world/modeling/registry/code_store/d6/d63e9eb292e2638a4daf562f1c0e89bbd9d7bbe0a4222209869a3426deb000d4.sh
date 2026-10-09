#!/usr/bin/env bash
# Agent M: the Kethara CONTROL -- tile 31 recomputed on the CANDIDATE field (v36, flags off; the candidate's final refit tiles
# copied with tile_0031.npz removed). Reproducible re-run => tile 31's new checkpoint == the candidate's, the output == the
# candidate's; otherwise a re-run tile is not reproducible across the v33 refit and v36.
S="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_M"
SW="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_M"
P="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad"
until grep -q "ALL DONE" "$S/logs/seq_kt_rebuild.log" 2>/dev/null; do sleep 15; done
while :; do
  free=$(wmic OS get FreePhysicalMemory | tr -dc '0-9\n' | grep -v '^$' | head -1)
  [ "${free:-0}" -ge 15000000 ] && break
  echo "$(date +%H:%M:%S) waiting: free ${free} kB"; sleep 60
done
if [ ! -d "$S/stageD/work_control_ke/kethara" ]; then
  mkdir -p "$S/stageD/work_control_ke/kethara" && cp "$P/_work_refit_kethara/kethara/"tile_[0-9][0-9][0-9][0-9].npz "$S/stageD/work_control_ke/kethara/" && rm "$S/stageD/work_control_ke/kethara/tile_0031.npz"
  echo "copied $(ls "$S/stageD/work_control_ke/kethara" | wc -l) KE tiles (tile 31 removed)"
fi
KEC="../intermediates/rf1/uplift_field_20260927_v1_kethara"
if [ ! -d "$S/stageD/control_v36_ke" ]; then
  echo "$(date +%H:%M:%S) START control_v36_ke (free ${free} kB)"
  bash "$S/run_stageD.sh" l3_mountain_lem_v36.py kethara "$KEC" "$SW/stageD/control_v36_ke" "$SW/stageD/work_control_ke/kethara" agentM_control_v36_ke > "$S/logs/stageD_control_v36_ke.log" 2>&1
  echo "$(date +%H:%M:%S) END control_v36_ke exit $? $(tail -1 "$S/logs/stageD_control_v36_ke.log")"
fi
echo "$(date +%H:%M:%S) ALL DONE"
