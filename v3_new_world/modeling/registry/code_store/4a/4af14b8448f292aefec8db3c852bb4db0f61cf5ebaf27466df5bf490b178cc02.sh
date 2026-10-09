#!/usr/bin/env bash
# S12 chain Q4 (2026-09-26, day session): LP v6 -- the D27 REFIT of chain Q3 (ADQ-116: the author's go).
#   Stage C: chain Q2's field uplift_field_20260926_v4_lp, unchanged (no Stage C run).
#   Stage D: driver v18 --plateau-hill-ceiling --plateau-hill-base-fit (the D27 repair; audit F40), RESUMING chain Q2's
#            tiles from a COPY of the archive (intermediates/archive_s12_20260925/_work_chain_q2/lp) placed in this
#            session's scratchpad by the caller (WORK below). Same field path and arguments: the signature matches.
#   -> Stage E v2 (fjord trough set) -> Stage F v6 -> integrity v3 -> QA v2 -> plates v3 (pub-dir S12_sheet_build_v4)
#   -> review sites / crops -> the R94 fjord review -> hill_cap_check_v2 (the D27 measure on the result).
# Generations *_20260926_v6_lp. The v5 set stays as the review baseline.
cd "$(dirname "$0")"
RF="../intermediates/rf1"
T="python c1_tracked_run_v2.py --retries 3"
G=20260926
step() {
  echo "== START $1 $(date +%H:%M:%S)"
  shift
  "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|giving up|gates|super river|antecedent|flood:|png|soft ceiling|plateau-hill|tiles to run" | tail -8
  echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"
}
WORK="$1"
[ -n "$WORK" ] || { echo "usage: $0 <work root holding lp/ tiles copied from the archive>"; exit 2; }
for pass in 1 2 3; do
  echo "== PASS $pass"
  slug=lp
  PART=partition_20260924_v17d_lp
  FR="$RF/fjord_regions_${G}_v1_lp"
  FLD="$RF/uplift_field_${G}_v4_$slug"; LEM="$RF/mountain_lem_${G}_v6_$slug"; GLA="$RF/glacial_${G}_v6_$slug"
  V17="$RF/heights_v17_${G}_v6_$slug"; INT="$RF/drainage_integrity_${G}_v6_$slug"; QA="$RF/routing_qa_${G}_v6_$slug"
  PL="$RF/plates_v17_${G}_v6_$slug"; SITES="$RF/review_sites_${G}_v6_$slug"; PLR="$RF/plates_review_${G}_v6_$slug"; FRV="$RF/plates_fjord_review_${G}_v6_lp"; HCC="$RF/hill_cap_check_${G}_v6_$slug"
  [ -d "$LEM" ] || step "stageD_v18_$slug" $T --authority "R100-7 item 2 (D27 first); ADQ-116 (the author's go, 2026-09-26); audit F40" --why "Stage D v18 (the D27 repair: plateau hills' ceiling lifted with their start and their grown relief fitted about the plateau base), resuming chain Q2's tiles from the archive copy, $slug v6" \
    -- l3_mountain_lem_v18.py --slug $slug --field "$FLD" --out "$LEM" --work "$WORK/$slug" --iso-mode fine \
       --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 14 --upland-steps 300 \
       --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --tag "sheet_${slug}_v6"
  [ -d "$GLA" ] || step "stageE_v2_$slug" $T --authority "ADQ-83 (a) (R85); R93-2 (trough lakes infilled); R94" --why "Stage E v2 (fjord trough set on LP) on the v6 Stage D, $slug" \
    -- l3_glacial_v2.py --slug $slug --field "$FLD" --lem "$LEM" --out "$GLA" --fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5
  [ -d "$V17" ] || step "stageF_v6_$slug" $T --authority "R96, R97, R98; the fidelity specification points 5, 11" --why "Stage F v6 on the v6 Stage D, $slug" \
    -- l3_plains_stage_v6.py --slug $slug --field "$FLD" --lem "$LEM" --glacial "$GLA" --out "$V17" --plains-variety --super-rivers 1 --cliff-island 0.20
  [ -d "$INT" ] || step "integrity_v3_$slug" $T --authority "the fidelity specification point 8; R80-2; R12; R15-8" --why "drainage integrity v3, $slug (v6 candidate)" \
    -- l3_drainage_integrity_v3.py --slug $slug --heights "$V17/${slug}_elev_v17.npy" --partition $PART --field "$FLD" --out "$INT"
  [ -d "$QA" ] || step "routingQA_v2_$slug" $T --authority "the fidelity specification points 6, 7, 8, 13" --why "routing QA v2 of the v6 final surface, $slug" \
    -- c1_terrain_routing_qa_v2.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --lem "$LEM" --field "$FLD" \
       --sinks "$INT/${slug}_integrity_sinks.npy" --basins "$INT/${slug}_integrity_basins.npy" --out "$QA"
  [ -d "$PL" ] || step "plates_v3_$slug" $T --authority "R93-R100; the fidelity specification" --why "sheet sign-off plates of the v6 final surface, $slug" \
    -- plates_sheet_build_v3.py --slug $slug --v17 "$V17" --lem "$LEM" --glacial "$GLA" --field "$FLD" --heights "$INT/${slug}_elev_integrity.npy" \
       --pub-dir S12_sheet_build_v4 --out "$PL"
  [ -d "$SITES" ] || step "review_sites_$slug" $T --authority "the fidelity specification point 13" --why "review sites chosen from the v6 build, $slug" \
    -- c1_review_sites_v1.py --slug $slug --field "$FLD" --v17 "$V17" --integrity "$INT" --partition $PART --out "$SITES"
  if [ -d "$SITES" ] && [ ! -d "$PLR" ]; then
    CROPS=()
    while IFS= read -r line; do line="${line%$'\r'}"; [ -n "$line" ] && CROPS+=(--crop "$line"); done < "$SITES/crops.txt"
    step "plates_review_$slug" $T --authority "the fidelity specification point 13" --why "review crops of the v6 final surface beside their references, $slug" \
      -- plates_review_v1.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --out "$PLR" \
         --title "$slug heights v17 candidate ${G}_v6 (final surface; D27 refit, driver v18): review sites chosen from the build" "${CROPS[@]}"
  fi
  [ -d "$FRV" ] || [ ! -d "$INT" ] || step "plates_fjord_review_lp" $T --authority "R94, R95; the fidelity specification point 10" --why "R94 fjord review of the LP candidate v6" \
    -- plates_fjord_review_v1.py --slug lp --origin 0 0 --field "$FLD" --regions "$FR" --start "$LEM/lp_lem_start.npy" --lem "$LEM/lp_lem.npy" \
       --glacial "$GLA/lp_glacial.npy" --final "$INT/lp_elev_integrity.npy" --partition $PART --out "$FRV" --crop 560 3380 260 560 --km-px 0.9 \
       --transect "E-W 700|700|3420|700|3900" --transect "E-W 880|880|3500|880|3980" --transect "E-W 1000|1000|3300|1000|3760" \
       --title "LP heights v17 candidate ${G}_v6 (D27 refit, driver v18): the R94 fjord upland, Stage E troughs, F v6, integrity v3"
  [ -d "$HCC" ] || [ ! -d "$INT" ] || step "hill_cap_check_$slug" $T --authority "audit D27 / F40; ADQ-116" --why "the D27 measure on the v6 result, $slug" \
    -- _s12_patchers/scratch_2026-09-26/hill_cap_check_v2.py --slug $slug --field "$FLD" --partition $PART --lem "$LEM" --integrity "$INT" --out "$HCC"
  [ -d "$PLR" ] && [ -d "$FRV" ] && [ -d "$HCC" ] && break
done
echo "== CHAIN Q4 DONE $(date +%H:%M:%S)"
