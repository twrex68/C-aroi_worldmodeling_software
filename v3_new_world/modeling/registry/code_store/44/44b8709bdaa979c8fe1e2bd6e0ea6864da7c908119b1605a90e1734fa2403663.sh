#!/usr/bin/env bash
# agent_F scratch (untracked): Stage C v18 on ET / LP with the tracked fields' exact arguments (+ extra flags).
#   bash run_stagec.sh <et|lp> <name> [extra v18 flags ...]
# Output: $SP/fields/<name>/ ; log $SP/fields/<name>.log. A crash without traceback is retried (host CPU).
SP="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_F"
RF="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1"
export PYTHONPATH="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SH="$1"; NM="$2"; shift 2
mkdir -p "$SP/fields"
OUT="$SP/fields/$NM"
[ -d "$OUT" ] && { echo "== $NM exists, skipped"; exit 0; }
if [ "$SH" = "et" ]; then
  ARGS=(--slug ela_tarem --part "$RF/partition_20260925_v17e_ela_tarem" --ruled "$RF/range_types_ruled_20260925_v4" --atlas "$RF/range_atlas_20260924_v1"
        --ranges "$RF/ranges_20260925_v4_ela_tarem" --extra "$RF/partition_20260925_v17e_ela_tarem/promotion.json" --lone-uplands --island-uplands
        --release-upland-passes --canyons large,medium --canyon-apron 0.3 --lc-sigma-km 45 --lc-k 3.0
        --regions "$RF/rough_region_bindings_20260926_v1/rough_region_bindings_all_v1.json" --region-env-sigma-km 60)
else
  ARGS=(--slug lp --part "$RF/partition_20260924_v17d_lp" --ruled "$RF/range_types_ruled_20260925_v4" --atlas "$RF/range_atlas_20260924_v1"
        --fjord-regions "$RF/fjord_regions_20260926_v2_lp" --lone-uplands --island-uplands --release-upland-passes --lc-sigma-km 45 --lc-k 3.0
        --regions "$RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json" --region-env-sigma-km 60)
fi
cd "$SP"
for try in 1 2 3; do
  echo "== $NM try $try $(date +%H:%M:%S)" | tee -a "$SP/fields/$NM.log"
  T0=$(date +%s)
  python run_v18.py "${V18:-$SP/l3_uplift_field_v18.py}" "${ARGS[@]}" "$@" --out "$OUT" >> "$SP/fields/$NM.log" 2>&1
  rc=$?; T1=$(date +%s)
  echo "exit $rc wall $((T1-T0)) s $(date +%H:%M:%S)" | tee -a "$SP/fields/$NM.log"
  [ $rc -eq 0 ] && break
  grep -q Traceback "$SP/fields/$NM.log" && break
  [ -d "$OUT" ] && mv "$OUT" "$OUT.crash$try"
done
