#!/usr/bin/env bash
# S12 chain M (R93: ADQ-99 fix round; R93-4 maximum detail): Ela Tarem first (no fjord-coast districts, so the fjord
# decision does not touch it). Stage C v8 (channel spacing >= 10 km2, rounded gap fill) -> driver v9 (isotropic tiles at
# the FINER axis) -> Stage E v2 (fjord set at defaults: ET has no fjord family) -> Stage F v2 (pre-relief floor for
# plains in mountain districts) -> plates v2. LP follows after the author's fjord-coast decision (chain M2).
cd "$(dirname "$0")"
RF="../intermediates/rf1"
WORK="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad/_work_chain_m"
T="python c1_tracked_run_v2.py --retries 3"
A="R93 (ADQ-99 fix round; R93-4 maximum detail, heights and illiriac relief kept)"
step() {
  echo "== START $1 $(date +%H:%M:%S)"
  shift
  "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|giving up|all_green|gates" | tail -4
  echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"
}
slug=ela_tarem
PART="$RF/partition_20260925_v17e_ela_tarem"
EXTRA="--ranges $RF/ranges_20260925_v4_ela_tarem --extra $RF/partition_20260925_v17e_ela_tarem/promotion.json"
FLD="$RF/uplift_field_20260925_v8_$slug"; LEM="$RF/mountain_lem_20260925_v4_$slug"
GLA="$RF/glacial_20260925_v4_$slug"; V17="$RF/heights_v17_20260925_v4_$slug"; PL="$RF/plates_v17_20260925_v4_$slug"
for pass in 1 2 3; do
  echo "== PASS $pass"
  [ -d "$FLD" ] || step "stageC_v8_$slug" $T --authority "$A" --why "Stage C v8: channel spacing >= 10 km2 (dissected/volcanic/hills), rounded gap fill, $slug" \
    -- l3_uplift_field_v8.py --slug $slug --part "$PART" --ruled "$RF/range_types_ruled_20260925_v4" --atlas "$RF/range_atlas_20260924_v1" $EXTRA --out "$FLD"
  [ -d "$LEM" ] || step "stageD_v9_$slug" $T --authority "$A; R90-2 calibration" --why "Stage D v9: isotropic tiles at the finer axis (maximum detail), $slug" \
    -- l3_mountain_lem_v9.py --slug $slug --field "$FLD" --out "$LEM" --work "$WORK/$slug" --iso-mode fine \
       --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --tag "sheet_$slug"
  [ -d "$GLA" ] || step "stageE_v2_$slug" $T --authority "ADQ-83 (a) (R85); $A" --why "Stage E v2 (created-depth reporting; fjord set at defaults), $slug" \
    -- l3_glacial_v2.py --slug $slug --field "$FLD" --lem "$LEM" --out "$GLA"
  [ -d "$V17" ] || step "stageF_v2_$slug" $T --authority "ADQ-55 B3, ADQ-70..73 (R85); R82-3/4; $A" --why "Stage F v2 (pre-relief floor, mountain-district plains) -> heights v17 candidate v4, $slug" \
    -- l3_plains_stage_v2.py --slug $slug --field "$FLD" --lem "$LEM" --glacial "$GLA" --out "$V17"
  [ -d "$PL" ] || step "plates_$slug" $T --authority "$A" --why "heights v17 v4 sign-off plates, $slug" \
    -- plates_sheet_build_v2.py --slug $slug --v17 "$V17" --lem "$LEM" --glacial "$GLA" --field "$FLD" --out "$PL"
  [ -d "$PL" ] && break
done
echo "== CHAIN M DONE $(date +%H:%M:%S)"
