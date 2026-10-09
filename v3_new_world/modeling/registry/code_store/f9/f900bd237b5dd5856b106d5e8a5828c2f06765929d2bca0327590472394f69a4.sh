#!/usr/bin/env bash
# agent_F scratch (untracked): Stage C on Sironia with the coordinator's argument line (LP's without fjord regions).
#   bash run_si.sh <script path> <name> [extra flags ...]
SP="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_F"
RF="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1"
export PYTHONPATH="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SRC="$1"; NM="$2"; shift 2
mkdir -p "$SP/fields"
OUT="$SP/fields/$NM"
[ -d "$OUT" ] && { echo "== $NM exists, skipped"; exit 0; }
ARGS=(--slug sironia --part "$RF/partition_20260924_v17b_sironia" --ruled "$RF/range_types_ruled_20260925_v4" --atlas "$RF/range_atlas_20260924_v1"
      --lone-uplands --island-uplands --release-upland-passes --lc-sigma-km 45 --lc-k 3.0
      --regions "$RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json" --region-env-sigma-km 60)
cd "$SP"
for try in 1 2 3; do
  echo "== $NM try $try $(date +%H:%M:%S)" | tee -a "$SP/fields/$NM.log"
  T0=$(date +%s)
  python run_v18.py "$SRC" "${ARGS[@]}" "$@" --out "$OUT" >> "$SP/fields/$NM.log" 2>&1
  rc=$?; T1=$(date +%s)
  echo "exit $rc wall $((T1-T0)) s $(date +%H:%M:%S)" | tee -a "$SP/fields/$NM.log"
  [ $rc -eq 0 ] && break
  grep -q Traceback "$SP/fields/$NM.log" && break
  [ -d "$OUT" ] && mv "$OUT" "$OUT.crash$try"
done
