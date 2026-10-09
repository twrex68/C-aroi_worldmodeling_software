#!/usr/bin/env bash
# STAGE H chain v3 (Agent K, 2026-10-01; PROPOSED) = chain v2 with the R112 / follow-up versions: LAYOUT V3 on SPEC V3 (the plateau's
# closed plan basins drained -- the straight NW-SE line; the soft-clipped plateau variance; the hill-ring cone fade; R112-1's rift
# raise; R112-3's radial canyon courses on W-ISL-02 / 03 / 06), FIELD V3 (R112-3's erodibility on those islands), SEAM GRADE V5
# (R106-4 once: the layout's own cliff arcs are not re-graded; the dry/null gate outside the water patches), STAGE E V5 with
# --ice-limit-band 2500,3000 --troughs follow --cirques open (R112-2 / ADQ-162). Everything else, and the order, is chain v2's.
#   usage: bash c1_stageH_chain_v3.sh <generation tag> <fresh work root>
# New files to install first (beyond chain v2's): stageH_layout_spec_v3.json, l3_world_island_layout_v3.py, l3_world_island_field_v3.py,
#   l3_seam_grade_v5.py, l3_glacial_v5.py (patchers make_world_island_layout_v3.py, make_world_island_field_v3.py,
#   make_seam_grade_v5.py, make_glacial_v5.py).
# --- chain v2's header (kept) ---
# STAGE H chain v2 (Agent K, 2026-10-01; PROPOSED): the Farhold world islands from the FRAME RECORD to the FINAL SURFACE, every step
# through the tracked wrapper. v1's steps through Stage D with R111 folded in -- outline v2 (the adopted feather core v4), LAYOUT V2
# on SPEC V2 (R111 / ADQ-160: Titha's three rift zones and its second, older shield with the ridgeline; on spec v1 layout v2 ==
# v1), FIELD V2 (the R111 zones 17 / 18; the held cells and gorge trunks in their island's upland unit, so seam grade v4 grades no
# interior seam around them -- v1's field let it ramp the young shield +2,910 m and dam Mon Alar's side canyons), driver v36 --
# then chain v6's post-D order (scripts/c1_s12_rollout_v6.sh) with the world-island inputs:
#   the geometry DATA generation      c1_world_island_transform_v1 -> rf1/c1/refit_drymatched_20260918/farhold_group (the integrator's choice)
#   the heights-v13/v14 stand-ins     l3_world_island_standins_v1  -> rf1/heights_v13_standin_<G>_farhold_group (read by --h13 / --h14)
#   the districts                     l3_world_island_districts_v1 -> rf1/districts_20261001_v11 (sparse; cearoi_districts_loader_v2)
#   the L8-equivalent hydrology        c1_world_island_l8_v1        -> rf1/l8_routing_20260924_v16_p2d_farhold_group (the slug-keyed
#                                     folder Stage E / F, integrity and routing QA read; on the seam-graded surface)
#   then seam grade v4 -> Stage E v4 -> Stage F v8 -> spike grade v1 -> sea-cliff collapse v1 -> integrity v5 -> routing QA v3 ->
#   plates v5 -> review sites v1 -> review plates v2 -> hill-cap check v5 -> the 1,100 m gate c1_sea_cliff_check_v2.
#   Stage F runs with --cliff-island 0 (the Stage H cliffs are the layout's, carried through Stage D; the stand-ins hold no record
#   arcs) and --super-rivers 0 (R97 names no world island).
#   The slug-keyed data generations (the refit record, districts v11, the L8 folder) are not tag-keyed: the chain refuses to go on
#   if districts v11 or the L8 folder already exist from another partition / surface (retire them first).
#   usage: bash c1_stageH_chain_v2.sh <generation tag, e.g. 20261001_v2> <fresh work root>
#   environment: STAGEH_FEATHER_CORE (default v4: adopted), STAGEH_STOP_AFTER_D, STAGEH_PUB (the plates' Review folder, default
#   S12_world_islands_H), STAGEH_SPEC (default stageH_layout_spec_v2.json).
# New files to install first: stageH_layout_spec_v2.json, l3_world_island_layout_v2.py, l3_world_island_field_v2.py (patchers
#   make_world_island_layout_v2.py / make_world_island_field_v2.py on v1), c1_world_island_transform_v1.py, c1_world_island_l8_v1.py,
#   l3_world_island_standins_v1.py, l3_world_island_districts_v1.py, cearoi_districts_loader_v2.py, l3_glacial_v4.py,
#   l3_plains_stage_v8.py, l3_drainage_integrity_v5.py, plates_sheet_build_v5.py, _s12_patchers/scratch_2026-09-26/hill_cap_check_v5.py
#   (the six post-D versions from the patchers make_*.py with stageH_patchcore_v1.py).
cd "$(dirname "$0")"
RF="../intermediates/rf1"
T="python c1_tracked_run_v2.py --retries 3"
G="$1"; WORK="$2"
[ -n "$G" ] && [ -n "$WORK" ] || { echo "usage: $0 <generation tag> <fresh work root>"; exit 2; }
SLUG=farhold_group
CORE="${STAGEH_FEATHER_CORE:-v4}"
PUB="${STAGEH_PUB:-S12_world_islands_H}"
FR="$RF/world_island_frames_20261001_v1/$SLUG/frame.json"
OL="$RF/world_island_outline_${G}_$SLUG"
PART="partition_${G}_$SLUG"
FLD="$RF/uplift_field_${G}_$SLUG"
LEM="$RF/mountain_lem_${G}_$SLUG"
SPEC="${STAGEH_SPEC:-stageH_layout_spec_v3.json}"
REGIONS="$RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json"
KIND_SET="hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35"
HH="margin=150;sloc=30"
REFIT="$RF/c1/refit_drymatched_20260918/$SLUG"
H13="$RF/heights_v13_standin_${G}_$SLUG"
DIST="$RF/districts_20261001_v11"
L8="$RF/l8_routing_20260924_v16_p2d_$SLUG"
SG="$RF/seam_grade_${G}_$SLUG"; GLA="$RF/glacial_${G}_$SLUG"; V17="$RF/heights_v17_${G}_$SLUG"; SPK="$RF/spike_grade_${G}_$SLUG"
CC="$RF/sea_cliff_collapse_${G}_$SLUG"; INT="$RF/drainage_integrity_${G}_$SLUG"; QA="$RF/routing_qa_${G}_$SLUG"
PL="$RF/plates_v17_${G}_$SLUG"; SITES="$RF/review_sites_${G}_$SLUG"; PLR="$RF/plates_review_${G}_$SLUG"
HCC="$RF/hill_cap_check_v5_${G}_$SLUG"; SCC="$RF/sea_cliff_check_v2_${G}_$SLUG"
step() { echo "== START $1 $(date +%H:%M:%S)"; shift; "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|giving up|gates|all_green|inlet|completion|DONE|cliff|precomp|domain_px|mass|vacuous|png" | tail -14; echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"; }
# ---- through Stage D (chain v1)
[ -d "$OL" ] || step outline $T --authority "R107-1/2/3/11/12/13; R109-1 (ADQ-155), R109-4 (ADQ-158); R86-1 (the feather fix adopted: core v4)" \
  --why "Stage H outlines on the group frame (outline v2, feather core $CORE)" -- l3_world_island_outline_v2.py --frame "$FR" --feather-core "$CORE" --out "$OL"
[ -d "$RF/$PART" ] || step layout $T --authority "R107-4, R107-5/6/7/8/9; R96, R106-4, R19, R23-1, derivation 11; R111 (ADQ-160: the rift zones and the second shield)" \
  --why "Stage H partition + plan surface from the outline (layout v3: R111 + R112-1 on Titha, the plan basins drained; R112-3 on the radial canyon islands)" -- l3_world_island_layout_v3.py --frame "$FR" --outline "$OL" --spec "$SPEC" --out "$RF/$PART"
[ -d "$FLD" ] || step field $T --authority "R107-6, R99 / Stage C v11 (the type-4 explicit path), R15-5; R111; R106-2 (the seam rule: one upland unit per island)" \
  --why "Stage H uplift field (field v3: the R111 zones; held cells and gorge trunks in their island's unit; R112-3's erodibility)" -- l3_world_island_field_v3.py --part "$RF/$PART" --spec "$SPEC" --out "$FLD"
[ -d "$LEM" ] || step stageD $T --authority "R107-6/9; the rollout chain v4/v6 Stage D flags; R107-10" --why "Stage D v36 on the Farhold group frame" \
  -- l3_mountain_lem_v36.py --slug $SLUG --field "$FLD" --out "$LEM" --work "$WORK/$SLUG" --iso-mode fine \
     --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 14 --upland-steps 300 \
     --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence \
     --upland-u-headroom --upland-peak-fit --pass-ramp --region-kinds "$REGIONS" --region-kind-set "$KIND_SET" --hill-headroom "$HH" --tag "stageH_${SLUG}_${G}"
[ -n "$STAGEH_STOP_AFTER_D" ] && { echo "== STAGE H: stopped after Stage D as asked $(date +%H:%M:%S)"; exit 0; }
[ -d "$LEM" ] || { echo "== STAGE H: no Stage D output"; exit 3; }
# ---- the world-island inputs of the post-D producers (data generations)
[ -d "$REFIT" ] || step transform $T --authority "R107-10; the integrator's post-D geometry choice (data, 2026-10-01)" --why "the frame's synthetic refit record (proved == the LatLonSheet arithmetic)" \
  -- c1_world_island_transform_v1.py --frame "$FR" --out "$REFIT"
[ -d "$H13" ] || step standins $T --authority "Stage H: the world islands' record is the plan surface" --why "heights-v13/v14 stand-ins for Stage F, integrity and the plates" \
  -- l3_world_island_standins_v1.py --slug $SLUG --partition $PART --out "$H13"
if [ -f "$DIST/${SLUG}_districts.json" ] && ! grep -q "$PART" "$DIST/${SLUG}_districts.json"; then
  echo "== STAGE H: $DIST holds $SLUG districts from another partition (not $PART): retire them before this tag"; exit 5; fi
[ -f "$DIST/${SLUG}_districts.json" ] || step districts $T --authority "Stage H (R107-4/6/9): districts from the authored zones" --why "the sparse districts generation v11 (loader v2)" \
  -- l3_world_island_districts_v1.py --slug $SLUG --partition $PART --out "$DIST"
# ---- chain v6's post-D order
[ -d "$SG" ] || step seam $T --authority "R106-2, R106-4 (once: the layout's arcs carry it); ADQ-137" --why "seam grade v5, $SLUG" \
  -- l3_seam_grade_v5.py --slug $SLUG --lem "$LEM" --field "$FLD" --part "$RF/$PART" --out "$SG" --apron-frac 0 --keep-share 0.10 --auto-crops 3
if [ -f "$L8/${SLUG}_l8_report.json" ] && ! grep -q "seam_grade_${G}_$SLUG" "$L8/${SLUG}_l8_report.json"; then
  echo "== STAGE H: $L8 was routed on another surface (not seam_grade_${G}_$SLUG): retire it before this tag"; exit 5; fi
[ -d "$L8" ] || step l8 $T --authority "Stage H: the L8-equivalent hydrology (the forcing and kernels of c1_l8_route_sheet_v16, p2d freeze)" --why "L8 for the world islands, on the seam-graded surface" \
  -- c1_world_island_l8_v1.py --slug $SLUG --heights "$SG/${SLUG}_lem.npy" --partition $PART --out "$L8"
[ -d "$GLA" ] || step stageE $T --authority "ADQ-83 (a) (R85); R93-2; R107-12 (Titha's summit: the snowline rule); R112-2 (ADQ-162: no glacial carving below ~2,500-3,000 m, less artificial)" --why "Stage E v5 (the world-island options), $SLUG" \
  -- l3_glacial_v5.py --slug $SLUG --field "$FLD" --lem "$SG" --out "$GLA" --fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5 \
     --ice-limit-band 2500,3000 --troughs follow --cirques open
[ -d "$V17" ] || step stageF $T --authority "R98; the fidelity specification points 5, 11; R96 / R107-7 (cliffs carried from the layout: --cliff-island 0)" --why "Stage F v8, $SLUG" \
  -- l3_plains_stage_v8.py --slug $SLUG --field "$FLD" --lem "$SG" --glacial "$GLA" --out "$V17" --plains-variety --super-rivers 0 --cliff-island 0 --h13 "$H13" --h14 "$H13/${SLUG}_elev_v14.npy"
[ -d "$SPK" ] || step spike $T --authority "R110-1 (ADQ-159); audit D36" --why "the spike grade, $SLUG" \
  -- l3_spike_grade_v1.py --slug $SLUG --heights "$V17/${SLUG}_elev_v17.npy" --partition $PART --out "$SPK" --min-excess-m 1100 --max-cells 3
[ -d "$CC" ] || step collapse $T --authority "R107-7; R108-1" --why "the 1,100 m sea-cliff collapse, $SLUG" \
  -- l3_sea_cliff_collapse_v1.py --slug $SLUG --heights "$SPK/${SLUG}_elev_despiked.npy" --partition $PART --field "$FLD" --out "$CC" --limit-m 1100 --talus-deg 35
[ -d "$INT" ] || step integrity $T --authority "the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a)" --why "drainage integrity v5, $SLUG" \
  -- l3_drainage_integrity_v5.py --slug $SLUG --heights "$CC/${SLUG}_elev_collapsed.npy" --partition $PART --field "$FLD" --out "$INT" --h13 "$H13"
[ -d "$QA" ] || step routingQA $T --authority "the fidelity specification points 6, 7, 8, 13" --why "routing QA v3, $SLUG" \
  -- c1_terrain_routing_qa_v3.py --slug $SLUG --heights "$INT/${SLUG}_elev_integrity.npy" --partition $PART --lem "$SG" --field "$FLD" \
     --sinks "$INT/${SLUG}_integrity_sinks.npy" --basins "$INT/${SLUG}_integrity_basins.npy" --out "$QA"
[ -d "$PL" ] || step plates $T --authority "R107; the fidelity specification" --why "sheet plates of the Stage H final surface" \
  -- plates_sheet_build_v5.py --slug $SLUG --v17 "$V17" --lem "$SG" --glacial "$GLA" --field "$FLD" --heights "$INT/${SLUG}_elev_integrity.npy" --pub-dir $PUB --out "$PL" --h13 "$H13"
[ -d "$SITES" ] || step review_sites $T --authority "the fidelity specification point 13" --why "review sites of the Stage H build" \
  -- c1_review_sites_v1.py --slug $SLUG --field "$FLD" --v17 "$V17" --integrity "$INT" --partition $PART --out "$SITES"
if [ -d "$SITES" ] && [ ! -d "$PLR" ]; then
  CROPS=()
  while IFS= read -r line; do line="${line%$'\r'}"; [ -n "$line" ] && CROPS+=(--crop "$line"); done < "$SITES/crops.txt"
  step plates_review $T --authority "the fidelity specification point 13" --why "review crops of the Stage H final surface beside their references" \
    -- plates_review_v2.py --slug $SLUG --heights "$INT/${SLUG}_elev_integrity.npy" --partition $PART --out "$PLR" \
       --title "$SLUG heights v17 STAGE H ${G} (final surface): review sites chosen from the build" "${CROPS[@]}"
fi
[ -d "$HCC" ] || step hill_cap $T --authority "audit D27 / F40, D28 / F44" --why "the D27/D28 measure (v5) on the Stage H build" \
  -- _s12_patchers/scratch_2026-09-26/hill_cap_check_v5.py --slug $SLUG --field "$FLD" --partition $PART --lem "$SG" --integrity "$INT" --out "$HCC"
[ -d "$SCC" ] || step sea_cliff_check $T --authority "R107-7; R108-1" --why "the 1,100 m sea-cliff gate on the Stage H final surface" \
  -- c1_sea_cliff_check_v2.py --slug $SLUG --heights "$INT/${SLUG}_elev_integrity.npy" --partition $PART --out "$SCC"
if [ -d "$PLR" ] && [ -d "$HCC" ] && [ -d "$SCC" ]; then echo "== STAGE H $G DONE $(date +%H:%M:%S)"; else echo "== STAGE H $G NOT DONE $(date +%H:%M:%S)"; exit 4; fi
