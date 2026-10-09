#!/usr/bin/env bash
# S12 chain N5 (2026-09-26): LP -- chain N's Stage D resumed with 14 workers (chain N stopped at 00:17), then the corrected tail of N3, tracked, one run at a time.
#   Stage F v5 (land floor in the antecedent carve; the canyon trunk out of the record gate; de-duplicated mouths)
#   -> drainage integrity v3 (water gaps through ranges up to 800 m; trench limit 80 km)
#   -> routing QA v2 -> sheet plates v3 -> review sites -> review crops -> (LP) the R94 fjord review.
# Generations *_20260926_v2_<slug>; they reuse chain N's Stage C / D / E (v1) generations.
cd "$(dirname "$0")"
RF="../intermediates/rf1"
T="python c1_tracked_run_v2.py --retries 3"
G=20260926
step() {
  echo "== START $1 $(date +%H:%M:%S)"
  shift
  "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|giving up|gates|super river|antecedent|flood:|png" | tail -6
  echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"
}
for pass in 1 2 3; do
  echo "== PASS $pass"
  for slug in lp; do        # ET is rebuilt from Stage D in chain N4 (the family roughness)
    PART=partition_20260924_v17d_lp
    FLD="$RF/uplift_field_${G}_v1_$slug"; LEM="$RF/mountain_lem_${G}_v1_$slug"; GLA="$RF/glacial_${G}_v1_$slug"
    WORK="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad/_work_chain_n"
    [ -d "$LEM" ] || step "stageD_v12_$slug" $T --authority "R93-R99; the fidelity specification (2026-09-25); R93-4 (fine isotropic tiles); R94 raise-then-carve" --why "Stage D v12: transient uplands, parallel fine tiles, $slug (14 workers, family roughness)" \
      -- l3_mountain_lem_v12.py --slug $slug --field "$FLD" --out "$LEM" --work "$WORK/$slug" --iso-mode fine \
         --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 14 --upland-steps 300 --family-rough --tag "sheet_$slug"
    [ -d "$GLA" ] || step "stageE_v2_$slug" $T --authority "ADQ-83 (a) (R85); R93-2 (trough lakes infilled); R94" --why "Stage E v2 (fjord trough set on LP), $slug" \
      -- l3_glacial_v2.py --slug $slug --field "$FLD" --lem "$LEM" --out "$GLA" --fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5
    V17="$RF/heights_v17_${G}_v2_$slug"; INT="$RF/drainage_integrity_${G}_v2_$slug"; QA="$RF/routing_qa_${G}_v2_$slug"
    PL="$RF/plates_v17_${G}_v2_$slug"; SITES="$RF/review_sites_${G}_v2_$slug"; PLR="$RF/plates_review_${G}_v2_$slug"
    [ -d "$V17" ] || step "stageF_v5_$slug" $T --authority "R96, R97, R98; the fidelity specification points 5, 11" --why "Stage F v5 (land floor in the antecedent carve), $slug" \
      -- l3_plains_stage_v5.py --slug $slug --field "$FLD" --lem "$LEM" --glacial "$GLA" --out "$V17" --plains-variety --super-rivers 1 --cliff-island 0.20
    [ -d "$INT" ] || step "integrity_v3_$slug" $T --authority "the fidelity specification point 8; R80-2; R12; R15-8" --why "drainage integrity v3 (water gaps through ranges), $slug" \
      -- l3_drainage_integrity_v3.py --slug $slug --heights "$V17/${slug}_elev_v17.npy" --partition $PART --field "$FLD" --out "$INT"
    [ -d "$QA" ] || step "routingQA_v2_$slug" $T --authority "the fidelity specification points 6, 7, 8, 13" --why "routing QA v2 of the final surface (v2), $slug" \
      -- c1_terrain_routing_qa_v2.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --lem "$LEM" --field "$FLD" \
         --sinks "$INT/${slug}_integrity_sinks.npy" --basins "$INT/${slug}_integrity_basins.npy" --out "$QA"
    [ -d "$PL" ] || step "plates_v3_$slug" $T --authority "R93-R99; the fidelity specification" --why "sheet sign-off plates of the final surface (heights v17 candidate v2), $slug" \
      -- plates_sheet_build_v3.py --slug $slug --v17 "$V17" --lem "$LEM" --glacial "$GLA" --field "$FLD" --heights "$INT/${slug}_elev_integrity.npy" \
         --pub-dir S12_sheet_build_n --out "$PL"
    [ -d "$SITES" ] || step "review_sites_$slug" $T --authority "the fidelity specification point 13" --why "review sites chosen from the build, $slug" \
      -- c1_review_sites_v1.py --slug $slug --field "$FLD" --v17 "$V17" --integrity "$INT" --partition $PART --out "$SITES"
    if [ -d "$SITES" ] && [ ! -d "$PLR" ]; then
      CROPS=()
      while IFS= read -r line; do [ -n "$line" ] && CROPS+=(--crop "$line"); done < "$SITES/crops.txt"
      step "plates_review_$slug" $T --authority "the fidelity specification point 13" --why "review crops of the final surface beside their references, $slug" \
        -- plates_review_v1.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --out "$PLR" \
           --title "$slug heights v17 candidate ${G}_v2 (final surface): review sites chosen from the build" "${CROPS[@]}"
    fi
    if [ $slug = lp ]; then
      FRV="$RF/plates_fjord_review_${G}_v2_lp"; FR="$RF/fjord_regions_${G}_v1_lp"
      [ -d "$FRV" ] || step "plates_fjord_review_lp" $T --authority "R94, R95; the fidelity specification point 10" --why "R94 fjord review of the LP candidate v2" \
        -- plates_fjord_review_v1.py --slug lp --origin 0 0 --field "$FLD" --regions "$FR" --start "$LEM/lp_lem_start.npy" --lem "$LEM/lp_lem.npy" \
           --glacial "$GLA/lp_glacial.npy" --final "$INT/lp_elev_integrity.npy" --partition $PART --out "$FRV" --crop 560 3380 260 560 --km-px 0.9 \
           --transect "E-W 700|700|3420|700|3900" --transect "E-W 880|880|3500|880|3980" --transect "E-W 1000|1000|3300|1000|3760" \
           --title "LP heights v17 candidate ${G}_v2: the R94 fjord upland (transient 35 Myr, fine), Stage E troughs, F v5, integrity v3"
    fi
  done
  done_all=1
  for slug in lp; do [ -d "$RF/plates_review_${G}_v2_$slug" ] || done_all=0; done
  [ -d "$RF/plates_fjord_review_${G}_v2_lp" ] || done_all=0
  [ $done_all = 1 ] && break
done
echo "== CHAIN N5 DONE $(date +%H:%M:%S)"
