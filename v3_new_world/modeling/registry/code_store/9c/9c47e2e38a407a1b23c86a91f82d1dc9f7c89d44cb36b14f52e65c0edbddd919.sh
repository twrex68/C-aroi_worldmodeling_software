#!/usr/bin/env bash
# S12 chain L2 (supersedes chain L after its LP sheet review: Stage C v7 foothill ramps de-combed, driver v7 floor capped
# at the ceiling; new generations v7 / v2) -- chain L header follows:
# S12 chain L (ADQ-98 GO; the author 2026-09-25: "build full sheet, include plains uplifts, cliffs, carving, and all"):
# the FULL-SHEET build of heights v17 on LP and Ela Tarem, one tracked run at a time:
#   Stage C v6 (R91 margins) -> Stage D v6 (full sheet, group tiles, plains held) -> Stage E v1 (glacial)
#   -> Stage F v1 (plains: pre-relief B 3, dissection, fans, floors, meanders, deltas, lake beds, Riftlands floor)
#   -> sign-off plates.
# Stage D tiles checkpoint to $WORK (outside the data roots) so a host crash resumes instead of restarting; the chain
# makes up to three passes (each stage is skipped once its generation exists), because the host also throws
# corrupted-state Python exceptions (exit 1) that the tracked runner does not retry.
cd "$(dirname "$0")"
RF="../intermediates/rf1"
WORK="${WORK:-C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad/_work_chain_l2}"
T="python c1_tracked_run_v2.py --retries 3"
A="ADQ-98 GO; the author 2026-09-25 'build full sheet, include plains uplifts, cliffs, carving, and all'"
step() {  # name, then the tracked command
  echo "== START $1 $(date +%H:%M:%S)"
  shift
  "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|giving up|all_green|gates" | tail -4
  echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"
}
for pass in 1 2 3; do
echo "== PASS $pass"
for slug in lp ela_tarem; do
  if [ "$slug" = "lp" ]; then
    PART="$RF/partition_20260924_v17d_lp"; EXTRA=""
  else
    PART="$RF/partition_20260925_v17e_ela_tarem"
    EXTRA="--ranges $RF/ranges_20260925_v4_ela_tarem --extra $RF/partition_20260925_v17e_ela_tarem/promotion.json"
  fi
  FLD="$RF/uplift_field_20260925_v7_$slug"; LEM="$RF/mountain_lem_20260925_v2_$slug"
  GLA="$RF/glacial_20260925_v2_$slug"; V17="$RF/heights_v17_20260925_v2_$slug"
  [ -d "$FLD" ] || step "stageC_v7_$slug" $T --authority "R91 (ADQ-97); $A" --why "Stage C v7: R91 margins (foothill ramps de-combed), enclosed holes, lone family areas, $slug" \
    -- l3_uplift_field_v7.py --slug $slug --part "$PART" --ruled "$RF/range_types_ruled_20260925_v4" --atlas "$RF/range_atlas_20260924_v1" $EXTRA --out "$FLD"
  [ -d "$LEM" ] || step "stageD_v7_$slug" $T --authority "$A; R90-2 calibration" --why "Stage D full sheet (group tiles, plains held), calibrated setting, $slug" \
    -- l3_mountain_lem_v7.py --slug $slug --field "$FLD" --out "$LEM" --work "$WORK/$slug" \
       --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --tag "sheet_$slug"
  [ -d "$GLA" ] || step "stageE_v1_$slug" $T --authority "ADQ-83 (a) (R85); $A" --why "Stage E glacial pass (first build), $slug" \
    -- l3_glacial_v1.py --slug $slug --field "$FLD" --lem "$LEM" --out "$GLA"
  [ -d "$V17" ] || step "stageF_v1_$slug" $T --authority "ADQ-55 B3, ADQ-70..73 (R85); R82-3/4; $A" --why "Stage F plains/floors/fans/meanders/deltas/lake beds -> heights v17 candidate, $slug" \
    -- l3_plains_stage_v1.py --slug $slug --field "$FLD" --lem "$LEM" --glacial "$GLA" --out "$V17"
  PL="$RF/plates_v17_20260925_v2_$slug"
  [ -d "$PL" ] || step "plates_$slug" $T --authority "$A" --why "heights v17 sign-off plates, $slug" \
    -- plates_sheet_build_v1.py --slug $slug --v17 "$V17" --lem "$LEM" --glacial "$GLA" --field "$FLD" --out "$PL"
done
[ -d "$RF/plates_v17_20260925_v2_lp" ] && [ -d "$RF/plates_v17_20260925_v2_ela_tarem" ] && break
done
echo "== CHAIN L2 DONE $(date +%H:%M:%S)"
