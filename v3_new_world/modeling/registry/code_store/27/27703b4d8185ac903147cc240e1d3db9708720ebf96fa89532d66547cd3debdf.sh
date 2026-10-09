#!/usr/bin/env bash
# usage: launch.sh <v23|v24> <name> <y0> <x0> <h> <w> [extra flags...]
S="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_D"
M="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling"
export PYTHONPATH="$M/scripts"
ver=$1; name=$2; y0=$3; x0=$4; h=$5; w=$6; shift 6
if [ "$ver" = v23 ]; then EXE=("$M/scripts/l3_mountain_lem_v23.py"); else EXE=("$S/run_v24.py"); fi
cd "$S"
start=$(date +%s)
python "${EXE[@]}" --slug lp --field "$M/intermediates/rf1/uplift_field_20260926_v6_lp" --out "runs/$name" --work "work/$name" --iso-mode fine \
  --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 6 --upland-steps 300 \
  --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence \
  --upland-u-headroom --upland-peak-fit --window $y0 $x0 $h $w --tag "$name" "$@" > "runs/$name.log" 2>&1
rc=$?
echo "$name exit $rc wall $(( $(date +%s) - start )) s" | tee -a runs/walltimes.txt
