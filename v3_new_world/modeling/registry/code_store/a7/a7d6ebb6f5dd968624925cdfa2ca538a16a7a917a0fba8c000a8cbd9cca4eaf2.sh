#!/usr/bin/env bash
# agent_E: one Stage D window run with the Kethara rollout line (mountain_lem_20260927_v1_kethara's PROVENANCE: the Q6 flags,
# --region-kinds bindings v2, the rollout KIND_SET), --workers 6, a fresh work folder; for LP pass --slug-lp (the v6 field).
# usage: launch_ke.sh <v29|v30|v30lit> <name> <y0> <x0> <h> <w> [lp]
S="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_E"
M="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling"
export PYTHONPATH="$M/scripts"
ver=$1; name=$2; y0=$3; x0=$4; h=$5; w=$6; which=${7:-kethara}
case "$ver" in
  v29) EXE=("$M/scripts/l3_mountain_lem_v29.py");;
  v30) EXE=("$S/run_v30.py");;
  v30lit) EXE=("$S/run_v30lit.py");;
esac
if [ "$which" = lp ]; then SLUG=lp; FLD="$M/intermediates/rf1/uplift_field_20260926_v6_lp"; KS="hill and valley:0.35:50"
else SLUG=kethara; FLD="$M/intermediates/rf1/uplift_field_20260927_v1_kethara"; KS="hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35"; fi
B="$M/intermediates/rf1/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json"
cd "$S"; mkdir -p runs_ke work_ke
start=$(date +%s)
for attempt in 1 2 3; do
  python "${EXE[@]}" --slug $SLUG --field "$FLD" --out "runs_ke/$name" --work "work_ke/${name}_t$attempt" --iso-mode fine \
    --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 6 --upland-steps 300 \
    --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence \
    --upland-u-headroom --upland-peak-fit --pass-ramp --region-kinds "$B" --region-kind-set "$KS" \
    --window $y0 $x0 $h $w --tag "$name" > "runs_ke/$name.log.$attempt" 2>&1
  rc=$?
  cp "runs_ke/$name.log.$attempt" "runs_ke/$name.log"
  if [ -f "runs_ke/$name/report.json" ]; then break; fi
  if grep -q "Traceback\|REFUSED" "runs_ke/$name.log.$attempt"; then break; fi
  echo "$name attempt $attempt died (rc $rc) without output; retrying" | tee -a runs_ke/walltimes.txt
done
echo "$name exit $rc wall $(( $(date +%s) - start )) s attempts $attempt" | tee -a runs_ke/walltimes.txt
