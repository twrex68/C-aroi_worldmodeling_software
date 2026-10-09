#!/usr/bin/env bash
# S12 chain L3: Ela Tarem only, driver v8 (lone identity: one summit per lone, R22) after chain L2's ET Stage D showed one
# twin-topped lone (gate red). Stage D re-assembles from chain L2's saved tiles (same field, same parameters: the tile
# signature matches), then Stage E, Stage F and the plates; then the calibration-window scores for LP v2 + ET v3.
cd "$(dirname "$0")"
RF="../intermediates/rf1"
WORK="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad/_work_chain_l2"
T="python c1_tracked_run_v2.py --retries 3"
A="ADQ-98 GO; the author 2026-09-25 'build full sheet, include plains uplifts, cliffs, carving, and all'"
step() {
  echo "== START $1 $(date +%H:%M:%S)"
  shift
  "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|giving up|all_green|gates" | tail -4
  echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"
}
slug=ela_tarem
FLD="$RF/uplift_field_20260925_v7_$slug"; LEM="$RF/mountain_lem_20260925_v3_$slug"
GLA="$RF/glacial_20260925_v3_$slug"; V17="$RF/heights_v17_20260925_v3_$slug"; PL="$RF/plates_v17_20260925_v3_$slug"
for pass in 1 2 3; do
  echo "== PASS $pass"
  [ -d "$LEM" ] || step "stageD_v8_$slug" $T --authority "$A; R22 lone identity" --why "Stage D v8 (one summit per lone) re-assembled from the L2 tiles, $slug" \
    -- l3_mountain_lem_v8.py --slug $slug --field "$FLD" --out "$LEM" --work "$WORK/$slug" \
       --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --tag "sheet_$slug"
  [ -d "$GLA" ] || step "stageE_v1_$slug" $T --authority "ADQ-83 (a) (R85); $A" --why "Stage E glacial pass on Stage D v8, $slug" \
    -- l3_glacial_v1.py --slug $slug --field "$FLD" --lem "$LEM" --out "$GLA"
  [ -d "$V17" ] || step "stageF_v1_$slug" $T --authority "ADQ-55 B3, ADQ-70..73 (R85); R82-3/4; $A" --why "Stage F -> heights v17 candidate (v3), $slug" \
    -- l3_plains_stage_v1.py --slug $slug --field "$FLD" --lem "$LEM" --glacial "$GLA" --out "$V17"
  [ -d "$PL" ] || step "plates_$slug" $T --authority "$A" --why "heights v17 sign-off plates (v3), $slug" \
    -- plates_sheet_build_v1.py --slug $slug --v17 "$V17" --lem "$LEM" --glacial "$GLA" --field "$FLD" --out "$PL"
  SC="$RF/v17_window_scores_20260925_v2"
  [ -d "$SC" ] || step "scores" $T --authority "ADQ-98 / R92 (sheet sign-off evidence)" --why "calibration-window scores: LP v2 + ET v3" \
    -- c1_v17_window_score_v1.py --windows "$RF/lem_sweep_windows_20260924_v2.json" \
       --builds lp:$RF/mountain_lem_20260925_v2_lp:$RF/heights_v17_20260925_v2_lp ela_tarem:$LEM:$V17 --out "$SC"
  [ -d "$PL" ] && [ -d "$SC" ] && break
done
echo "== CHAIN L3 DONE $(date +%H:%M:%S)"
