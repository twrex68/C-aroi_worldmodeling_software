#!/usr/bin/env bash
# agent_E: one Stage D window run with the chain Q6 LP flags (6 workers), a FRESH work folder per run.
# usage: launch.sh <v24|v25> <name> <y0> <x0> <h> <w> [extra flags...]
# A run that dies without writing its output (the host CPU crashes at random) is retried up to 3 times.
S="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_E"
M="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling"
export PYTHONPATH="$M/scripts"
ver=$1; name=$2; y0=$3; x0=$4; h=$5; w=$6; shift 6
if [ "$ver" = v24 ]; then EXE=("$M/scripts/l3_mountain_lem_v24.py"); else if [ "$ver" = v26 ]; then EXE=("$S/run_v26.py"); else EXE=("$S/run_v25.py"); fi; fi
cd "$S"
mkdir -p runs work
start=$(date +%s)
for attempt in 1 2 3; do
  python "${EXE[@]}" --slug lp --field "$M/intermediates/rf1/uplift_field_20260926_v6_lp" --out "runs/$name" --work "work/$name" --iso-mode fine \
    --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 6 --upland-steps 300 \
    --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence \
    --upland-u-headroom --upland-peak-fit --pass-ramp --window $y0 $x0 $h $w --tag "$name" "$@" > "runs/$name.log.$attempt" 2>&1
  rc=$?
  cp "runs/$name.log.$attempt" "runs/$name.log"
  if [ -f "runs/$name/report.json" ]; then break; fi
  if grep -q "Traceback\|REFUSED" "runs/$name.log.$attempt"; then break; fi
  echo "$name attempt $attempt died (rc $rc) without output; retrying" | tee -a runs/walltimes.txt
done
echo "$name exit $rc wall $(( $(date +%s) - start )) s attempts $attempt" | tee -a runs/walltimes.txt
