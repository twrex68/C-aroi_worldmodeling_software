#!/usr/bin/env bash
# Agent K (v5): k59_post_d.sh with chain v3's post-D versions -- seam grade v5 and Stage E v5 with the R112-2 options.
# Agent K (v4): the Stage H POST-D chain in SCRATCH (untracked), chain v6's order -- k51_post_d.sh generalised to any
# partition / field / Stage D folders (the R111 plan: layout v2 + field v2 + the scratch full-frame Stage D). Through the
# harness k50_run.py (the tracked chain's data generations emulated in scratch; every producer's exact source). One process
# at a time; free memory checked before each step (wait while < 15 GB).
#   bash k59_post_d.sh <run dir under stageH_v4> <partition dir> <field dir> <stage D dir>
set -u
K="$(cd "$(dirname "$0")" && pwd)"
P="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding"
S="$P/v3_new_world/modeling/scripts"
RF="$P/v3_new_world/modeling/intermediates/rf1"
R="$K/stageH_v4/$1"; mkdir -p "$R"
PART="$2"; FLD="$3"; LEM="$4"
NEW="$K/install/post_d"; INS="$K/install"
SLUG=farhold_group
FRAME="$RF/world_island_frames_20261001_v1/$SLUG/frame.json"
export CEAROI_PROJECT="$P" K50_NEW="$NEW" K50_RF_MIRROR="$K/stageH_v4/rf_mirror" K50_L8="$R/l8/l8_routing_20260924_v16_p2d_$SLUG" K50_V11="$R/districts_20261001_v11" K50_SLUG=$SLUG
H13="$R/heights_v13_standin_$SLUG"
SG="$R/seam_grade_$SLUG"; GLA="$R/glacial_$SLUG"; V17="$R/heights_v17_$SLUG"; SPK="$R/spike_grade_$SLUG"; CC="$R/sea_cliff_collapse_$SLUG"
INT="$R/drainage_integrity_$SLUG"; QA="$R/routing_qa_$SLUG"; PL="$R/plates_v17_$SLUG"; SITES="$R/review_sites_$SLUG"; PLR="$R/plates_review_$SLUG"
HCC="$R/hill_cap_check_v5_$SLUG"; SCC="$R/sea_cliff_check_v2_$SLUG"
run() {   # run <name> <source> <install path> args...
  local name="$1"; shift
  while :; do
    FREE=$(powershell -NoProfile -Command "[math]::Floor((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)"); FREE=${FREE//[$'\r\n ']/}
    [ "${FREE:-0}" -ge 15 ] && break
    echo "   free memory ${FREE} GB < 15 GB: waiting 60 s $(date +%H:%M:%S)"; sleep 60
  done
  echo "== START $name (free ${FREE} GB) $(date +%H:%M:%S)"
  python "$K/k50_run.py" "$@" > "$R/$name.log" 2>&1
  local rc=$?
  echo "== END $name exit $rc $(date +%H:%M:%S)"; tail -3 "$R/$name.log" | cut -c1-300
  return $rc
}
[ -d "$K50_RF_MIRROR/c1/refit_drymatched_20260918/$SLUG" ] || run transform "$INS/c1_world_island_transform_v1.py" c1_world_island_transform_v1.py --frame "$FRAME" --out "$K50_RF_MIRROR/c1/refit_drymatched_20260918/$SLUG" || exit 1
[ -d "$H13" ] || run standins "$INS/l3_world_island_standins_v1.py" l3_world_island_standins_v1.py --slug $SLUG --partition "$PART" --out "$H13" || exit 1
[ -f "$K50_V11/${SLUG}_districts.json" ] || run districts "$INS/l3_world_island_districts_v1.py" l3_world_island_districts_v1.py --slug $SLUG --partition "$PART" --out "$K50_V11" || exit 1
[ -d "$SG" ] || run seam "$NEW/l3_seam_grade_v5.py" l3_seam_grade_v5.py --slug $SLUG --lem "$LEM" --field "$FLD" --part "$PART" --out "$SG" --apron-frac 0 --keep-share 0.10 --auto-crops 3 || exit 1
[ -d "$K50_L8" ] || { mkdir -p "$R/l8"; run l8 "$INS/c1_world_island_l8_v1.py" c1_world_island_l8_v1.py --slug $SLUG --heights "$SG/${SLUG}_lem.npy" --partition "$PART" --out "$K50_L8"; } || exit 1
[ -d "$GLA" ] || run stageE "$NEW/l3_glacial_v5.py" l3_glacial_v5.py --slug $SLUG --field "$FLD" --lem "$SG" --out "$GLA" --fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5 --ice-limit-band 2500,3000 --troughs follow --cirques open || exit 1
[ -d "$V17" ] || run stageF "$NEW/l3_plains_stage_v8.py" l3_plains_stage_v8.py --slug $SLUG --field "$FLD" --lem "$SG" --glacial "$GLA" --out "$V17" --plains-variety --super-rivers 0 --cliff-island 0 --h13 "$H13" --h14 "$H13/${SLUG}_elev_v14.npy" || exit 1
[ -d "$SPK" ] || run spike "$S/l3_spike_grade_v1.py" l3_spike_grade_v1.py --slug $SLUG --heights "$V17/${SLUG}_elev_v17.npy" --partition "$PART" --out "$SPK" --min-excess-m 1100 --max-cells 3 || exit 1
[ -d "$CC" ] || run collapse "$S/l3_sea_cliff_collapse_v1.py" l3_sea_cliff_collapse_v1.py --slug $SLUG --heights "$SPK/${SLUG}_elev_despiked.npy" --partition "$PART" --field "$FLD" --out "$CC" --limit-m 1100 --talus-deg 35 || exit 1
[ -d "$INT" ] || run integrity "$NEW/l3_drainage_integrity_v5.py" l3_drainage_integrity_v5.py --slug $SLUG --heights "$CC/${SLUG}_elev_collapsed.npy" --partition "$PART" --field "$FLD" --out "$INT" --h13 "$H13" || exit 1
[ -d "$QA" ] || run routingQA "$S/c1_terrain_routing_qa_v3.py" c1_terrain_routing_qa_v3.py --slug $SLUG --heights "$INT/${SLUG}_elev_integrity.npy" --partition "$PART" --lem "$SG" --field "$FLD" --sinks "$INT/${SLUG}_integrity_sinks.npy" --basins "$INT/${SLUG}_integrity_basins.npy" --out "$QA" || exit 1
[ -d "$PL" ] || run plates "$NEW/plates_sheet_build_v5.py" plates_sheet_build_v5.py --slug $SLUG --v17 "$V17" --lem "$SG" --glacial "$GLA" --field "$FLD" --heights "$INT/${SLUG}_elev_integrity.npy" --no-publish --out "$PL" --h13 "$H13" || exit 1
[ -d "$SITES" ] || run review_sites "$S/c1_review_sites_v1.py" c1_review_sites_v1.py --slug $SLUG --field "$FLD" --v17 "$V17" --integrity "$INT" --partition "$PART" --out "$SITES" || exit 1
if [ ! -d "$PLR" ]; then
  CROPS=()
  while IFS= read -r line; do line="${line%$'\r'}"; [ -n "$line" ] && CROPS+=(--crop "$line"); done < "$SITES/crops.txt"
  run plates_review "$S/plates_review_v2.py" plates_review_v2.py --slug $SLUG --heights "$INT/${SLUG}_elev_integrity.npy" --partition "$PART" --out "$PLR" \
     --title "$SLUG heights v17 STAGE H R111 (scratch, Agent K): review sites chosen from the build" "${CROPS[@]}" || exit 1
fi
[ -d "$HCC" ] || run hill_cap "$NEW/hill_cap_check_v5.py" _s12_patchers/scratch_2026-09-26/hill_cap_check_v5.py --slug $SLUG --field "$FLD" --partition "$PART" --lem "$SG" --integrity "$INT" --out "$HCC" || exit 1
[ -d "$SCC" ] || run sea_cliff_check "$S/c1_sea_cliff_check_v2.py" c1_sea_cliff_check_v2.py --slug $SLUG --heights "$INT/${SLUG}_elev_integrity.npy" --partition "$PART" --out "$SCC" || exit 1
echo "== POST-D DONE $(date +%H:%M:%S)"
