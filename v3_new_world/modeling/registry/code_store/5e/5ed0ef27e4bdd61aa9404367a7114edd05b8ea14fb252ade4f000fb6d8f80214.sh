#!/usr/bin/env bash
# agent_B2 scratch (2026-09-26, untracked EVIDENCE): one Stage D window run (D28 test).
#   bash run_b2.sh <name> <driver.py> <workdir> <y0> <x0> <h> <w> [extra flags ...]
# Driver args = chain P4's Stage D line on the ET v5 field (mountain_lem_20260926_v6_ela_tarem PROVENANCE) with --workers 6
# and --window; the output goes to $SP/<name>, its log to $SP/<name>.log. A crash without traceback is retried once.
SCR="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_B2/runs"
NM="$1"; DRV="$2"; WK="$3"; Y0="$4"; X0="$5"; HH="$6"; WW="$7"; shift 7
cd "$SCR"
export PYTHONPATH="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
mkdir -p "$SP"
RF="../intermediates/rf1"
ARGS="--slug ela_tarem --field $RF/uplift_field_20260926_v5_ela_tarem --work $SP/$WK --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 6 --upland-steps 300 --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence --window $Y0 $X0 $HH $WW"
[ -d "$SP/$NM" ] && { echo "== $NM exists, skipped"; exit 0; }
for try in 1 2 3; do
  echo "== $NM try $try $(date +%H:%M:%S)" | tee -a "$SP/$NM.log"
  T0=$(date +%s)
  python "$DRV" $ARGS --out "$SP/$NM" --tag "$NM" "$@" >> "$SP/$NM.log" 2>&1
  rc=$?; T1=$(date +%s)
  echo "exit $rc wall $((T1-T0)) s $(date +%H:%M:%S)" | tee -a "$SP/$NM.log"
  [ $rc -eq 0 ] && break
  [ -d "$SP/$NM" ] && mv "$SP/$NM" "$SP/$NM.crash$try"
done
