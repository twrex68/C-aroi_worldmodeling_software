#!/usr/bin/env bash
# agent_J: one untracked Stage D window run (the chain v3 Stage D line, --workers 4, a fresh work folder under runs/).
# usage: bash run_driver.sh <driver.py> <slug> <field dir name under rf1> "<Y X H W>" <name> [extra flags...]
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
RF="../intermediates/rf1"
J="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_J/runs"
DRIVER="$1"; SLUG="$2"; FIELD="$3"; WIN="$4"; NAME="$5"; shift 5
REGIONS="$RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json"
KIND_SET="hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35"
case "$FIELD" in /*|?:*) FLD="$FIELD";; *) FLD="$RF/$FIELD";; esac
OUT="$J/$NAME"; WORK="$J/_work_$NAME"
[ -e "$OUT" ] && { echo "REFUSED: $OUT exists"; exit 2; }
WINARG=(); [ -n "$WIN" ] && WINARG=(--window $WIN)
echo "== $NAME start $(date +%T): $DRIVER $SLUG $FIELD window [$WIN] extra: $*"
python "$DRIVER" --slug "$SLUG" --field "$FLD" --out "$OUT" --work "$WORK" "${WINARG[@]}" --iso-mode fine \
  --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 4 --upland-steps 300 \
  --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence \
  --upland-u-headroom --upland-peak-fit --pass-ramp --region-kinds "$REGIONS" --region-kind-set "$KIND_SET" --hill-headroom "margin=150;sloc=30" \
  "$@" --tag "agentJ_$NAME" > "$J/$NAME.log" 2>&1
rc=$?
echo "== $NAME end exit $rc $(date +%T)"
exit $rc
