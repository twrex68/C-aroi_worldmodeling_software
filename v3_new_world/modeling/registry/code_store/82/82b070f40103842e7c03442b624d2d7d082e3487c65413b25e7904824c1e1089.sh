#!/usr/bin/env bash
# agent_E: one Stage D island-window run on agent_F's v18 contract fields, chain Q6 flags, --workers 6, fresh work folder.
# usage: launch_isl.sh <v26|v27> <on|off> <slug> <field dir> <name> <y0> <x0> <h> <w>
#   on = the Q6 line (with --upland-peak-fit); off = the same line without --upland-peak-fit
S="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_E"
M="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling"
export PYTHONPATH="$M/scripts"
ver=$1; pf=$2; slug=$3; fld=$4; name=$5; y0=$6; x0=$7; h=$8; w=$9
if [ "$ver" = v26 ]; then EXE=("$M/scripts/l3_mountain_lem_v26.py"); else EXE=("$S/run_v27.py"); fi
PF=(--upland-peak-fit); [ "$pf" = off ] && PF=()
cd "$S"; mkdir -p runs_isl work_isl
start=$(date +%s)
for attempt in 1 2 3; do
  python "${EXE[@]}" --slug "$slug" --field "$fld" --out "runs_isl/$name" --work "work_isl/${name}_t$attempt" --iso-mode fine \
    --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 6 --upland-steps 300 \
    --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence \
    --upland-u-headroom "${PF[@]}" --pass-ramp --window $y0 $x0 $h $w --tag "$name" > "runs_isl/$name.log.$attempt" 2>&1
  rc=$?
  cp "runs_isl/$name.log.$attempt" "runs_isl/$name.log"
  if [ -f "runs_isl/$name/report.json" ]; then break; fi
  if grep -q "Traceback\|REFUSED" "runs_isl/$name.log.$attempt"; then break; fi
  echo "$name attempt $attempt died (rc $rc) without output; retrying" | tee -a runs_isl/walltimes.txt
done
echo "$name exit $rc wall $(( $(date +%s) - start )) s attempts $attempt" | tee -a runs_isl/walltimes.txt
