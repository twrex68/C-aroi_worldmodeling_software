#!/usr/bin/env bash
# agent_F scratch (untracked): one Stage D window run with scripts/l3_mountain_lem_v27.py and the rollout's argument line
# (c1_s12_rollout_v1.sh: --region-kinds <regions file> --region-kind-set KIND_SET), --workers 6, --window.
#   bash run_lem27.sh <slug> <field dir> <regions json> <name> <y0> <x0> <h> <w>
SP="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_F"
SCR="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
export PYTHONPATH="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SLUG="$1"; FLD="$2"; REG="$3"; NM="$4"; Y0="$5"; X0="$6"; HH="$7"; WW="$8"
KIND_SET="hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35"
mkdir -p "$SP/lem" "$SP/work"
OUT="$SP/lem/$NM"
[ -d "$OUT" ] && { echo "== $NM exists, skipped"; exit 0; }
cd "$SCR"
for try in 1 2 3; do
  WK="$SP/work/${NM}_t$try"
  echo "== $NM try $try $(date +%H:%M:%S)" | tee -a "$SP/lem/$NM.log"
  T0=$(date +%s)
  python l3_mountain_lem_v27.py --slug "$SLUG" --field "$FLD" --out "$OUT" --work "$WK" --iso-mode fine \
     --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 6 --upland-steps 300 \
     --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence \
     --upland-u-headroom --upland-peak-fit --pass-ramp --region-kinds "$REG" --region-kind-set "$KIND_SET" \
     --window "$Y0" "$X0" "$HH" "$WW" --tag "agentF_$NM" >> "$SP/lem/$NM.log" 2>&1
  rc=$?; T1=$(date +%s)
  echo "exit $rc wall $((T1-T0)) s $(date +%H:%M:%S)" | tee -a "$SP/lem/$NM.log"
  [ $rc -eq 0 ] && break
  tail -5 "$SP/lem/$NM.log" | grep -q Traceback && break
  [ -d "$OUT" ] && mv "$OUT" "$OUT.crash$try"
done
