#!/usr/bin/env bash
# agent_A2 scratch (2026-09-26, untracked EVIDENCE): a Stage D window test set on one work folder.
#   bash run_window.sh <slug> <field gen> <y0> <x0> <h> <w> <folder> <name|driver|flags> [<name|driver|flags> ...]
# Driver args = agent_A's run_window.sh line (chain P2 / Q3's Stage D line + chain Q4's D27 flags) with --workers 4 and
# the P4 --pass-saddles flag always on (the tiles are then shared by every run in the folder); the per-run flags add
# --lone-prominence or not (commas between flags). The driver path is relative to the scripts folder or absolute.
SCR="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SLUG="$1"; FLDG="$2"; Y0="$3"; X0="$4"; HH="$5"; WW="$6"; SP="$7"; shift 7
cd "$SCR"
export PYTHONPATH="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
mkdir -p "$SP"
RF="../intermediates/rf1"
ARGS="--slug $SLUG --field $RF/$FLDG --work $SP/work --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 4 --upland-steps 300 --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --window $Y0 $X0 $HH $WW"
run() {
  local nm="$1"; local drv="$2"; shift 2
  [ -d "$SP/$nm" ] && { echo "== $nm exists, skipped"; return; }
  for try in 1 2 3; do
    local t0=$(date +%s)
    echo "== $nm try $try $(date +%H:%M:%S)"
    python "$drv" $ARGS --out "$SP/$nm" --tag "$nm" "$@" >> "$SP/$nm.log" 2>&1
    rc=$?; echo "exit $rc wall $(( $(date +%s) - t0 )) s"
    [ $rc -eq 0 ] && break
    [ -d "$SP/$nm" ] && mv "$SP/$nm" "$SP/$nm.crash$try"
  done
}
for spec in "$@"; do
  nm="${spec%%|*}"; rest="${spec#*|}"; drv="${rest%%|*}"; fl="${rest#*|}"
  run "$nm" "$drv" ${fl//,/ }
done
echo "== DONE $(date +%H:%M:%S)"
