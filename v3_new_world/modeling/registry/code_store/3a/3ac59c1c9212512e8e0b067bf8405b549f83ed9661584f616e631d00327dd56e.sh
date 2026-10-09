#!/usr/bin/env bash
# agent_A scratch (2026-09-26, untracked EVIDENCE): ADQ-112 / R100-4 window tests on Ela Tarem corridor 4 (throat y3588
# x3946), window 3388 3746 400x400. Driver args = chain P2's Stage D line + the D27 flags of chain Q4 (the current build),
# --workers 2. One work folder: v18 (the reference) makes the tiles; v19 off resumes them (must be bit-exact); the v18
# tiles are copied aside; v19 --pass-saddles reruns only the tiles holding a shaped pass.
#   bash run_et_c4.sh <driver_v19.py> <tag>
SCR="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_A/et_c4"
D19="$1"; TAG="$2"
cd "$SCR"
export PYTHONPATH="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
mkdir -p "$SP"
RF="../intermediates/rf1"
ARGS="--slug ela_tarem --field $RF/uplift_field_20260926_v4_ela_tarem --work $SP/work --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 2 --upland-steps 300 --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --window 3388 3746 400 400"
run() {  # name, driver, extra args; one retry on a host crash (the log keeps both)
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
[ -d "$SP/work_v18_tiles" ] || cp -r "$SP/work" "$SP/work_v18_tiles"
run "v19ps_$TAG" "$D19" --pass-saddles
echo "== DONE $(date +%H:%M:%S)"
