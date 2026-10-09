#!/usr/bin/env bash
# S12 chain N (R93-R99 and the 14-point fidelity specification of 2026-09-25): the full-sheet candidates for LP and
# Ela Tarem, tracked, one run at a time (R73-1), resumable. Each step is skipped when its generation exists.
#   LP: fjord regions (R94) -> Stage C v11 (fjord uplands, lone clusters, islands, pass cols) -> Stage D v12 (transient
#       uplands, fine isotropic tiles, parallel) -> Stage E v2 (the fjord trough set) -> Stage F v4 (plains variety with
#       the antecedent carve, super river, island cliffs) -> drainage integrity v2 -> routing QA v2 -> sheet plates v3
#       -> the fjord review plate.
#   ET: Stage C v11 (lone clusters, islands, pass cols, the R99 canyon plateaus) -> D v12 -> E v2 -> F v4 -> integrity
#       -> QA -> plates.
cd "$(dirname "$0")"
RF="../intermediates/rf1"
WORK="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad/_work_chain_n"
T="python c1_tracked_run_v2.py --retries 3"
A="R93-R99; the fidelity specification (2026-09-25)"
G=20260926
step() {
  echo "== START $1 $(date +%H:%M:%S)"
  shift
  "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|giving up|all_green|gates|v12 |v9 uplands|super river|antecedent|canyon|flood:" | tail -8
  echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"
}
RULED="$RF/range_types_ruled_20260925_v4"; ATLAS="$RF/range_atlas_20260924_v1"
for pass in 1 2 3 4; do
  echo "== PASS $pass"
  for slug in ela_tarem lp; do       # ET first: its build does not depend on the fjord calibration
    if [ $slug = lp ]; then
      PART=partition_20260924_v17d_lp; EXTRA=""; CAN=""; FR="$RF/fjord_regions_${G}_v1_lp"; FRA="--fjord-regions $FR"
      ETS="--fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5"
      [ -d "$FR" ] || step "fjord_regions_lp" $T --authority "R94, R95 (fjord coasts)" --why "fjord regions for the R94 uplands (LP northern fjordland), tracked" \
        -- c1_fjord_regions_v1.py --slug lp --merge-km 800 --close-km 400 --taper-km 150 --wobble-km 90 --axis snap --out "$FR"
    else
      PART=partition_20260925_v17e_ela_tarem; EXTRA="--ranges $RF/ranges_20260925_v4_ela_tarem --extra $RF/$PART/promotion.json"
      CAN="--canyons large,medium"; FRA=""; ETS=""
    fi
    FLD="$RF/uplift_field_${G}_v1_$slug"; LEM="$RF/mountain_lem_${G}_v1_$slug"; GLA="$RF/glacial_${G}_v1_$slug"
    V17="$RF/heights_v17_${G}_v1_$slug"; INT="$RF/drainage_integrity_${G}_v1_$slug"; QA="$RF/routing_qa_${G}_v1_$slug"
    PL="$RF/plates_v17_${G}_v1_$slug"
    [ -d "$FLD" ] || step "stageC_v11_$slug" $T --authority "$A; R94/R95/R98/R99; ADQ R15-8 (pass cols)" --why "Stage C v11: uplands (fjord, lone cluster, island), pass cols, authored islands kept, canyon plateaus, $slug" \
      -- l3_uplift_field_v11.py --slug $slug --part "$RF/$PART" --ruled "$RULED" --atlas "$ATLAS" $EXTRA $FRA --lone-uplands --island-uplands --release-upland-passes $CAN --out "$FLD"
    [ -d "$LEM" ] || step "stageD_v12_$slug" $T --authority "$A; R93-4 (fine isotropic tiles); R94 raise-then-carve" --why "Stage D v12: transient uplands, parallel fine tiles, $slug" \
      -- l3_mountain_lem_v12.py --slug $slug --field "$FLD" --out "$LEM" --work "$WORK/$slug" --iso-mode fine \
         --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 6 --upland-steps 300 --tag "sheet_$slug"
    [ -d "$GLA" ] || step "stageE_v2_$slug" $T --authority "ADQ-83 (a) (R85); R93-2 (trough lakes infilled); R94" --why "Stage E v2 (fjord trough set on LP), $slug" \
      -- l3_glacial_v2.py --slug $slug --field "$FLD" --lem "$LEM" --out "$GLA" $ETS
    [ -d "$V17" ] || step "stageF_v4_$slug" $T --authority "ADQ-55 B3, ADQ-70..73 (R85); R96, R97, R98" --why "Stage F v4: variety with the antecedent carve, super river, island cliffs, $slug" \
      -- l3_plains_stage_v4.py --slug $slug --field "$FLD" --lem "$LEM" --glacial "$GLA" --out "$V17" --plains-variety --super-rivers 1 --cliff-island 0.20
    [ -d "$INT" ] || step "integrity_v2_$slug" $T --authority "the fidelity specification point 8; R80-2; R12" --why "drainage integrity v2 on the Stage F surface, $slug" \
      -- l3_drainage_integrity_v2.py --slug $slug --heights "$V17/${slug}_elev_v17.npy" --partition $PART --field "$FLD" --out "$INT"
    [ -d "$QA" ] || step "routingQA_v2_$slug" $T --authority "the fidelity specification points 6, 7, 8, 13" --why "routing QA v2 of the final surface, $slug" \
      -- c1_terrain_routing_qa_v2.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --lem "$LEM" --field "$FLD" \
         --sinks "$INT/${slug}_integrity_sinks.npy" --basins "$INT/${slug}_integrity_basins.npy" --out "$QA"
    [ -d "$PL" ] || step "plates_v3_$slug" $T --authority "$A" --why "sheet sign-off plates of the final surface (heights v17 candidate), $slug" \
      -- plates_sheet_build_v3.py --slug $slug --v17 "$V17" --lem "$LEM" --glacial "$GLA" --field "$FLD" --heights "$INT/${slug}_elev_integrity.npy" \
         --pub-dir S12_sheet_build_n --out "$PL"
  done
  done_all=1
  for slug in lp ela_tarem; do [ -d "$RF/plates_v17_${G}_v1_$slug" ] || done_all=0; done
  [ $done_all = 1 ] && break
done
echo "== CHAIN N DONE $(date +%H:%M:%S)"
