#!/usr/bin/env bash
# S12 chain Q6 (2026-09-27 00:40): LP v8 (generations *_20260927_v1_lp) -- LP v7 refitted on driver v24 --pass-ramp (ADQ-132 a, audit F49):
#   the Q5 tiles RESUMED from a copy (_work_chain_q6/lp); only the failing pass complex 14 is shaped (a 0.225 ramp floor on its approaches).
#   Stage C: the tracked field uplift_field_20260926_v6_lp (R103: regions v2, fjord regions v2 with LP-3) (l3_uplift_field_v17: the bound rough-country regions with the
#            60 km regional envelope, R102-1; regions file rf1/rough_region_bindings_20260926_v1). No Stage C run here.
#   Stage D: driver v23 with --plateau-hill-ceiling --plateau-hill-base-fit (D27) --pass-saddles --lone-prominence (R102-4..7)
#            --upland-u-headroom --upland-peak-fit (D28, ADQ-130; audit F43-F45; the cone repairs of v22, ADQ-129; v23: the plateau-lone lowering, F46).
#            FRESH tiles (the field changed). ~2-3 h at 14 workers.
#   -> Stage E v2 (fjord trough set) -> Stage F v6 -> integrity v3 -> QA v2 -> plates v3 (pub-dir S12_sheet_build_v7)
#   -> review sites / crops -> the R94 fjord review -> hill_cap_check_v3. Generations *_20260926_v7_lp. The v6 set stays as the record.
cd "$(dirname "$0")"
RF="../intermediates/rf1"
T="python c1_tracked_run_v2.py --retries 3"
G=20260926
GO=20260927
step() {
  echo "== START $1 $(date +%H:%M:%S)"
  shift
  "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|giving up|gates|super river|antecedent|flood:|png|soft ceiling|plateau-hill|tiles to run|pass_route|lone_prominence|headroom|peak fit|D28" | tail -10
  echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"
}
WORK="$1"
[ -n "$WORK" ] || { echo "usage: $0 <fresh work root>"; exit 2; }
for pass in 1 2 3; do
  echo "== PASS $pass"
  slug=lp
  PART=partition_20260924_v17d_lp
  FR="$RF/fjord_regions_${G}_v2_lp"
  FLD="$RF/uplift_field_${G}_v6_$slug"; LEM="$RF/mountain_lem_${GO}_v1_$slug"; GLA="$RF/glacial_${GO}_v1_$slug"
  V17="$RF/heights_v17_${GO}_v1_$slug"; INT="$RF/drainage_integrity_${GO}_v1_$slug"; QA="$RF/routing_qa_${GO}_v1_$slug"
  PL="$RF/plates_v17_${GO}_v1_$slug"; SITES="$RF/review_sites_${GO}_v1_$slug"; PLR="$RF/plates_review_${GO}_v1_$slug"; FRV="$RF/plates_fjord_review_${GO}_v1_lp"; HCC="$RF/hill_cap_check_v3_${GO}_v1_$slug"
  [ -d "$LEM" ] || step "stageD_v24_$slug" $T --authority "R100-2/R102-1 (regions), R102-4..7 (passes, lones), R103-1..2 (the LP field), F40 (D27), D28/F44 (ADQ-130 a assumed), F45 (ADQ-129 a assumed), F46, F49 (ADQ-132 a assumed); R103-6 (the rebuild)" --why "Stage D v24 on the v6 LP field: v23 flags plus --pass-ramp (the route floor on pass complex 14, ADQ-132 a assumed); the Q5 tiles resumed from a copy; $slug v8 = 20260927_v1" \
    -- l3_mountain_lem_v24.py --slug $slug --field "$FLD" --out "$LEM" --work "$WORK/$slug" --iso-mode fine \
       --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 14 --upland-steps 300 \
       --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence --upland-u-headroom --upland-peak-fit --pass-ramp --tag "sheet_${slug}_v8"
  [ -d "$GLA" ] || step "stageE_v2_$slug" $T --authority "ADQ-83 (a) (R85); R93-2 (trough lakes infilled); R94" --why "Stage E v2 (fjord trough set on LP) on the v8 Stage D, $slug" \
    -- l3_glacial_v2.py --slug $slug --field "$FLD" --lem "$LEM" --out "$GLA" --fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5
  [ -d "$V17" ] || step "stageF_v6_$slug" $T --authority "R96, R97, R98; the fidelity specification points 5, 11" --why "Stage F v6 on the v8 Stage D, $slug" \
    -- l3_plains_stage_v6.py --slug $slug --field "$FLD" --lem "$LEM" --glacial "$GLA" --out "$V17" --plains-variety --super-rivers 1 --cliff-island 0.20
  [ -d "$INT" ] || step "integrity_v3_$slug" $T --authority "the fidelity specification point 8; R80-2; R12; R15-8" --why "drainage integrity v3, $slug (v8 candidate)" \
    -- l3_drainage_integrity_v3.py --slug $slug --heights "$V17/${slug}_elev_v17.npy" --partition $PART --field "$FLD" --out "$INT"
  [ -d "$QA" ] || step "routingQA_v2_$slug" $T --authority "the fidelity specification points 6, 7, 8, 13" --why "routing QA v2 of the v8 final surface, $slug" \
    -- c1_terrain_routing_qa_v2.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --lem "$LEM" --field "$FLD" \
       --sinks "$INT/${slug}_integrity_sinks.npy" --basins "$INT/${slug}_integrity_basins.npy" --out "$QA"
  [ -d "$PL" ] || step "plates_v3_$slug" $T --authority "R93-R102; the fidelity specification" --why "sheet sign-off plates of the v8 final surface, $slug" \
    -- plates_sheet_build_v3.py --slug $slug --v17 "$V17" --lem "$LEM" --glacial "$GLA" --field "$FLD" --heights "$INT/${slug}_elev_integrity.npy" \
       --pub-dir S12_sheet_build_v7 --out "$PL"
  [ -d "$SITES" ] || step "review_sites_$slug" $T --authority "the fidelity specification point 13" --why "review sites chosen from the v8 build, $slug" \
    -- c1_review_sites_v1.py --slug $slug --field "$FLD" --v17 "$V17" --integrity "$INT" --partition $PART --out "$SITES"
  if [ -d "$SITES" ] && [ ! -d "$PLR" ]; then
    CROPS=()
    while IFS= read -r line; do line="${line%$'\r'}"; [ -n "$line" ] && CROPS+=(--crop "$line"); done < "$SITES/crops.txt"
    step "plates_review_$slug" $T --authority "the fidelity specification point 13" --why "review crops of the v8 final surface beside their references, $slug" \
      -- plates_review_v1.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --out "$PLR" \
         --title "$slug heights v17 candidate ${GO}_v1 = LP v8 (final surface; regions + envelope + D28 fit, v24 passes with the complex-14 ramp): review sites chosen from the build" "${CROPS[@]}"
  fi
  [ -d "$FRV" ] || [ ! -d "$INT" ] || step "plates_fjord_review_lp" $T --authority "R94, R95; the fidelity specification point 10" --why "R94 fjord review of the LP candidate v8 (20260927_v1)" \
    -- plates_fjord_review_v1.py --slug lp --origin 0 0 --field "$FLD" --regions "$FR" --start "$LEM/lp_lem_start.npy" --lem "$LEM/lp_lem.npy" \
       --glacial "$GLA/lp_glacial.npy" --final "$INT/lp_elev_integrity.npy" --partition $PART --out "$FRV" --crop 560 3380 260 560 --km-px 0.9 \
       --transect "E-W 700|700|3420|700|3900" --transect "E-W 880|880|3500|880|3980" --transect "E-W 1000|1000|3300|1000|3760" \
       --title "LP heights v17 candidate ${GO}_v1 = LP v8 (v24: the complex-14 ramp; the LP-3 tail): the R94 fjord upland, Stage E troughs, F v6, integrity v3"
  [ -d "$HCC" ] || [ ! -d "$INT" ] || step "hill_cap_check_v3_$slug" $T --authority "audit D27 / F40" --why "the D27 measure (v3) on the v8 result, $slug" \
    -- _s12_patchers/scratch_2026-09-26/hill_cap_check_v3.py --slug $slug --field "$FLD" --partition $PART --lem "$LEM" --integrity "$INT" --out "$HCC"
  [ -d "$PLR" ] && [ -d "$FRV" ] && [ -d "$HCC" ] && break
done
echo "== CHAIN Q6 DONE $(date +%H:%M:%S)"
