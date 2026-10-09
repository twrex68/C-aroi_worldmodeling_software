#!/usr/bin/env bash
# S12 chain Q2 (2026-09-26): LP v4 -- chain Q with Stage C v14 (the 2,000 m cap on islands without drawn mountains;
# chain Q's Stage C v13 lifted LP island 32 to 4,284 m). Chain Q was stopped at 02:03 in its Stage D.
#   Stage C v14 (R98 islands: size-scaled peaks + highland centres; R95 lone clusters: membership 45 km, erodibility 3.0;
#                the R94 fjord regions of chain N)
#   -> Stage D v13 (soft ceiling; family roughness v2; carving time: lone clusters 25 Myr, islands 12 Myr, fjords 35 Myr)
#   -> Stage E v2 (the fjord troughs) -> Stage F v6 -> drainage integrity v3 -> routing QA v2 -> sheet plates v3
#   -> review sites -> review crops (CRLF-safe) -> the R94 fjord review.
# Generations *_20260926_v4_lp (uplift_field_20260926_v3_lp is chain Q's superseded v13 field).
cd "$(dirname "$0")"
RF="../intermediates/rf1"
T="python c1_tracked_run_v2.py --retries 3"
G=20260926
step() {
  echo "== START $1 $(date +%H:%M:%S)"
  shift
  "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|giving up|gates|super river|antecedent|flood:|png|soft ceiling" | tail -8
  echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"
}
for pass in 1 2 3; do
  echo "== PASS $pass"
  slug=lp
  PART=partition_20260924_v17d_lp
  FR="$RF/fjord_regions_${G}_v1_lp"
  FLD="$RF/uplift_field_${G}_v4_$slug"; LEM="$RF/mountain_lem_${G}_v4_$slug"; GLA="$RF/glacial_${G}_v4_$slug"
  V17="$RF/heights_v17_${G}_v4_$slug"; INT="$RF/drainage_integrity_${G}_v4_$slug"; QA="$RF/routing_qa_${G}_v4_$slug"
  PL="$RF/plates_v17_${G}_v4_$slug"; SITES="$RF/review_sites_${G}_v4_$slug"; PLR="$RF/plates_review_${G}_v4_$slug"; FRV="$RF/plates_fjord_review_${G}_v4_lp"
  WORK="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad/_work_chain_q2"
  [ -d "$FLD" ] || step "stageC_v14_$slug" $T --authority "R94, R95, R98; the fidelity specification points 10, 11; the S12 critical review (2026-09-26)" --why "Stage C v14: islands with highlands (a 2,000 m cap without drawn mountains), wider carved lone-cluster uplands, $slug" \
    -- l3_uplift_field_v14.py --slug $slug --part $RF/$PART --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1 \
       --fjord-regions "$FR" --lone-uplands --island-uplands --release-upland-passes --lc-sigma-km 45 --lc-k 3.0 --out "$FLD"
  [ -d "$LEM" ] || step "stageD_v13_$slug" $T --authority "R93-R99; the fidelity specification points 4, 10, 11; the S12 critical review (2026-09-26)" --why "Stage D v13: soft ceiling, family roughness v2, uplands carved longer, $slug" \
    -- l3_mountain_lem_v13.py --slug $slug --field "$FLD" --out "$LEM" --work "$WORK/$slug" --iso-mode fine \
       --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 14 --upland-steps 300 \
       --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --tag "sheet_${slug}_v4"
  [ -d "$GLA" ] || step "stageE_v2_$slug" $T --authority "ADQ-83 (a) (R85); R93-2 (trough lakes infilled); R94" --why "Stage E v2 (fjord trough set on LP) on the v4 Stage D, $slug" \
    -- l3_glacial_v2.py --slug $slug --field "$FLD" --lem "$LEM" --out "$GLA" --fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5
  [ -d "$V17" ] || step "stageF_v6_$slug" $T --authority "R96, R97, R98; the fidelity specification points 5, 11" --why "Stage F v6, $slug" \
    -- l3_plains_stage_v6.py --slug $slug --field "$FLD" --lem "$LEM" --glacial "$GLA" --out "$V17" --plains-variety --super-rivers 1 --cliff-island 0.20
  [ -d "$INT" ] || step "integrity_v3_$slug" $T --authority "the fidelity specification point 8; R80-2; R12; R15-8" --why "drainage integrity v3, $slug (v4 candidate)" \
    -- l3_drainage_integrity_v3.py --slug $slug --heights "$V17/${slug}_elev_v17.npy" --partition $PART --field "$FLD" --out "$INT"
  [ -d "$QA" ] || step "routingQA_v2_$slug" $T --authority "the fidelity specification points 6, 7, 8, 13" --why "routing QA v2 of the v4 final surface, $slug" \
    -- c1_terrain_routing_qa_v2.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --lem "$LEM" --field "$FLD" \
       --sinks "$INT/${slug}_integrity_sinks.npy" --basins "$INT/${slug}_integrity_basins.npy" --out "$QA"
  [ -d "$PL" ] || step "plates_v3_$slug" $T --authority "R93-R99; the fidelity specification" --why "sheet sign-off plates of the v4 final surface, $slug" \
    -- plates_sheet_build_v3.py --slug $slug --v17 "$V17" --lem "$LEM" --glacial "$GLA" --field "$FLD" --heights "$INT/${slug}_elev_integrity.npy" \
       --pub-dir S12_sheet_build_v3 --out "$PL"
  [ -d "$SITES" ] || step "review_sites_$slug" $T --authority "the fidelity specification point 13" --why "review sites chosen from the v4 build, $slug" \
    -- c1_review_sites_v1.py --slug $slug --field "$FLD" --v17 "$V17" --integrity "$INT" --partition $PART --out "$SITES"
  if [ -d "$SITES" ] && [ ! -d "$PLR" ]; then
    CROPS=()
    while IFS= read -r line; do line="${line%$'\r'}"; [ -n "$line" ] && CROPS+=(--crop "$line"); done < "$SITES/crops.txt"
    step "plates_review_$slug" $T --authority "the fidelity specification point 13" --why "review crops of the v4 final surface beside their references, $slug" \
      -- plates_review_v1.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --out "$PLR" \
         --title "$slug heights v17 candidate ${G}_v4 (final surface): review sites chosen from the build" "${CROPS[@]}"
  fi
  [ -d "$FRV" ] || [ ! -d "$INT" ] || step "plates_fjord_review_lp" $T --authority "R94, R95; the fidelity specification point 10" --why "R94 fjord review of the LP candidate v4" \
    -- plates_fjord_review_v1.py --slug lp --origin 0 0 --field "$FLD" --regions "$FR" --start "$LEM/lp_lem_start.npy" --lem "$LEM/lp_lem.npy" \
       --glacial "$GLA/lp_glacial.npy" --final "$INT/lp_elev_integrity.npy" --partition $PART --out "$FRV" --crop 560 3380 260 560 --km-px 0.9 \
       --transect "E-W 700|700|3420|700|3900" --transect "E-W 880|880|3500|880|3980" --transect "E-W 1000|1000|3300|1000|3760" \
       --title "LP heights v17 candidate ${G}_v4: the R94 fjord upland (transient 35 Myr, fine), Stage E troughs, F v6, integrity v3"
  [ -d "$PLR" ] && [ -d "$FRV" ] && break
done
echo "== CHAIN Q2 DONE $(date +%H:%M:%S)"
