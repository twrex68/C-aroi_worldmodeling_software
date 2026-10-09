#!/usr/bin/env bash
# usage: run_d.sh <driver.py> <name> <y0> <x0> [extra args...]
MOD="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling"
AG="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_G"
DRV="$1"; NAME="$2"; Y0="$3"; X0="$4"; shift 4
export PYTHONPATH="$MOD/scripts"
RF="$MOD/intermediates/rf1"
REGIONS="$RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json"
KIND_SET="hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35"
cd "$MOD/scripts"
for try in 1 2 3; do
  [ -d "$AG/runs/$NAME" ] && break
  echo "== $NAME try $try $(date +%H:%M:%S)"
  S0=$SECONDS; python "$DRV" --slug kethara --field "$RF/uplift_field_20260927_v1_kethara" --out "$AG/runs/$NAME" --work "$AG/work/$NAME" \
    --window "$Y0" "$X0" 400 400 --iso-mode fine \
    --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 4 --upland-steps 300 \
    --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence \
    --upland-u-headroom --upland-peak-fit --pass-ramp --region-kinds "$REGIONS" --region-kind-set "$KIND_SET" --tag "agentG_$NAME" "$@"
  echo "== exit $? $(date +%H:%M:%S) WALL $((SECONDS-S0)) s"
done
