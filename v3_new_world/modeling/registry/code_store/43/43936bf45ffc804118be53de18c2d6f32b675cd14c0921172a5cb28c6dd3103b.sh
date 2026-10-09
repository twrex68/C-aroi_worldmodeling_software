#!/usr/bin/env bash
# agent_A scratch (2026-09-26, untracked EVIDENCE): ADQ-113 / R100-5 window tests on LP lone 148 (y1966 x6133), window
# 1791 5958 350x350. Driver args = chain Q3's Stage D line + the D27 flags of chain Q4 (the current build), --workers 2.
# v18 (the reference) made the tiles; every v19 run here is post-landscape-model, so all resume them:
#   v19 off (must be bit-exact), v19 --lone-prominence (auto), v19 --lone-prominence --lone-prominence-mode lower.
#   bash run_lp_l148.sh <driver_v19.py> <tag>
SCR="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_A/lp_l148"
D19="$1"; TAG="$2"
cd "$SCR"
export PYTHONPATH="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
RF="../intermediates/rf1"
ARGS="--slug lp --field $RF/uplift_field_20260926_v4_lp --work $SP/work --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 2 --upland-steps 300 --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --window 1791 5958 350 350"
run() {
  local nm="$1"; local drv="$2"; shift 2
  [ -d "$SP/$nm" ] && { echo "== $nm exists, skipped"; return; }
  for try in 1 2; do
    echo "== $nm try $try $(date +%H:%M:%S)"
    python "$drv" $ARGS --out "$SP/$nm" --tag "$nm" "$@" >> "$SP/$nm.log" 2>&1
    rc=$?; echo "exit $rc"
    [ $rc -eq 0 ] && break
    [ -d "$SP/$nm" ] && mv "$SP/$nm" "$SP/$nm.crash$try"
  done
}
run v18 l3_mountain_lem_v18.py
run "v19off_$TAG" "$D19"
run "v19lp_$TAG" "$D19" --lone-prominence
run "v19lplow_$TAG" "$D19" --lone-prominence --lone-prominence-mode lower
echo "== DONE $(date +%H:%M:%S)"
