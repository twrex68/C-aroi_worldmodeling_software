#!/usr/bin/env bash
# agent_A scratch (2026-09-26, untracked EVIDENCE): a Stage D window test set on one work folder.
#   bash run_window.sh <slug> <field gen> <y0> <x0> <h> <w> <folder> <driver_v19.py> <tag> <name:flags> [<name:flags> ...]
# Driver args = chain P2 / Q3's Stage D line (identical apart from the field) + chain Q4's D27 flags, --workers 2.
# v18 (the reference) runs first and makes the tiles; each "<name>:<flags>" then runs v19 as <name>_<tag> with the flags
# (use commas between flags: e.g. lp:--lone-prominence  low:--lone-prominence,--lone-prominence-mode,lower  off:).
SCR="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SLUG="$1"; FLDG="$2"; Y0="$3"; X0="$4"; HH="$5"; WW="$6"; SP="$7"; D19="$8"; TAG="$9"; shift 9
cd "$SCR"
export PYTHONPATH="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
mkdir -p "$SP"
RF="../intermediates/rf1"
ARGS="--slug $SLUG --field $RF/$FLDG --work $SP/work --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 2 --upland-steps 300 --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --window $Y0 $X0 $HH $WW"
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
for spec in "$@"; do
  nm="${spec%%:*}"; fl="${spec#*:}"
  run "${nm}_$TAG" "$D19" ${fl//,/ }
done
echo "== DONE $(date +%H:%M:%S)"
