#!/usr/bin/env bash
# STAGE H chain v1 (Agent K, 2026-10-01; PROPOSED, not run by Agent K -- every line below goes through the tracked wrapper):
# the Farhold world islands on ONE group frame (R107-10), from the frame record to the Stage D surface.
#   R107 (batch 23) + R109 (batch 25: ADQ-155 the V a sea bay with a narrow inlet; ADQ-158 inward bays) applied by the
#   outline producer v2; the layout (R107-4/6/7/8/9) by l3_world_island_layout_v1 + stageH_layout_spec_v1.json; the field
#   (the Stage C field contract, type-4 explicit uplands) by l3_world_island_field_v1; Stage D by driver v35 (v34 + the
#   adapter v2 + the type-4 strata guard; the eleven sheets bit-exact).
#   usage: bash c1_stageH_chain_v1.sh <generation tag, e.g. 20261001_v1> <fresh work root>
#   environment: STAGEH_FEATHER_CORE (v4 = the feather fix, Agent K's recommendation; v3 = the production core),
#                STAGEH_STOP_AFTER_D (set: stop after Stage D -- the steps after it need the inputs listed at the end).
# Files to install first (scripts/): c1_world_island_frames_v1.py (installed), cearoi_s12_sheet_geom_v2.py (installed),
#   l3_world_island_outline_v2.py (from _s12_patchers/make_world_island_outline_v2.py on v1), l3_world_island_layout_v1.py,
#   l3_world_island_field_v1.py, stageH_layout_spec_v1.json, l3_mountain_lem_v35.py (from _s12_patchers/make_mountain_lem_v35.py).
cd "$(dirname "$0")"
RF="../intermediates/rf1"
T="python c1_tracked_run_v2.py --retries 3"
G="$1"; WORK="$2"
[ -n "$G" ] && [ -n "$WORK" ] || { echo "usage: $0 <generation tag> <fresh work root>"; exit 2; }
SLUG=farhold_group
CORE="${STAGEH_FEATHER_CORE:-v4}"
FR="$RF/world_island_frames_20261001_v1/$SLUG/frame.json"
OL="$RF/world_island_outline_${G}_$SLUG"
PART="partition_${G}_$SLUG"
FLD="$RF/uplift_field_${G}_$SLUG"
LEM="$RF/mountain_lem_${G}_$SLUG"
SPEC="stageH_layout_spec_v1.json"
REGIONS="$RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json"
KIND_SET="hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35"
HH="margin=150;sloc=30"
step() { echo "== START $1 $(date +%H:%M:%S)"; shift; "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|giving up|gates|inlet|completion|DONE|cliff|precomp|domain_px" | tail -14; echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"; }
[ -d "$OL" ] || step outline $T --authority "R107-1/2/3/11/12/13 (batch 23); R109-1 (ADQ-155: a sea bay with a narrow inlet), R109-4 (ADQ-158: inward bays); R86-1" \
  --why "Stage H outlines on the group frame (outline v2: the V inlet held through the feather, the inward bays; feather core $CORE)" \
  -- l3_world_island_outline_v2.py --frame "$FR" --feather-core "$CORE" --out "$OL"
[ -d "$RF/$PART" ] || step layout $T --authority "R107-4 (the Titha plan), R107-5/6/7/8/9; R96, R106-4 (cliffs), R19, R23-1, derivation 11" \
  --why "Stage H partition + plan surface (zones, cliff arcs on the feathered coast <= 1,100 m, record lines) from the outline" \
  -- l3_world_island_layout_v1.py --frame "$FR" --outline "$OL" --spec "$SPEC" --out "$RF/$PART"
[ -d "$FLD" ] || step field $T --authority "R107-6 (forms by age), R99 / Stage C v11 (the type-4 explicit-plateau path), R15-5 (the 6,500 m datum)" \
  --why "Stage H uplift field (the Stage C contract; type-4 explicit uplands, ages as erodibility, the summit held)" \
  -- l3_world_island_field_v1.py --part "$RF/$PART" --spec "$SPEC" --out "$FLD"
[ -d "$LEM" ] || step stageD $T --authority "R107-6/9; the rollout chain v4's Stage D flags (R100-R106); R107-10" \
  --why "Stage D v36 (agent_M v35 tile plan + agent_K Stage H geometry; flags off = v34 on the eleven sheets) on the Farhold group frame (full sheet; the islands tile separately)" \
  -- l3_mountain_lem_v36.py --slug $SLUG --field "$FLD" --out "$LEM" --work "$WORK/$SLUG" --iso-mode fine \
     --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 14 --upland-steps 300 \
     --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence \
     --upland-u-headroom --upland-peak-fit --pass-ramp --region-kinds "$REGIONS" --region-kind-set "$KIND_SET" --hill-headroom "$HH" --tag "stageH_${SLUG}_${G}"
[ -n "$STAGEH_STOP_AFTER_D" ] && { echo "== STAGE H: stopped after Stage D as asked $(date +%H:%M:%S)"; exit 0; }
# ---- after Stage D (NOT runnable yet; Agent K v3 design note, STAGE_H_PROPOSAL.md v3.6): the rollout chain v4's seam grade -> E v3 ->
# F v7 -> integrity v4 -> routing QA v3 -> plates v4 -> review sites v1 / plates_review v2 -> hill cap v4 need, for this slug:
#   (1) the sheet geometry: new producer versions importing cearoi_s12_sheet_geom_v2 (eight producers; a patcher each, as v35;
#       null = the eleven sheets bit-exact by the adapter's T1 proof) -- or the integrator's alternative: the frame's synthetic
#       candidate_transform written to rf1/c1/refit_drymatched_20260918/farhold_group/ (identical to frame.json's, checked);
#       hill_cap_check needs its phys() to take a latlon frame and a guard for a sheet without hill cells (cls 6);
#   (2) L8-equivalent routing on the Stage D surface: rf1/l8_routing_<gen>_farhold_group/farhold_group_l8.npz with swe_peak_mm,
#       runoff_mm_yr, Q_ann_m3s, river_class, rcv, dest_kind, valley_lake, terminal_lake (a world-island L8 producer: the L8
#       water balance's P - ET sampled to the frame, D8 routing on the post-D surface);
#   (3) the heights-v13 / v14 stand-ins the producers read by name: farhold_group_elev_v13.npy (= the plan surface),
#       farhold_group_elev_v13_aux.npz (chan_mask zeros, cliff_arcs from the layout's `cliff` raster, protect bits from the
#       field's held cells), farhold_group_elev_v14.npy (= the plan) -- or new producer versions taking them as arguments;
#   (4) districts for purpose 'terrain' (Stage E / F recipes): a districts generation carrying farhold_group (the loader's
#       GENERATIONS list changes), the islands' recipe classes (volcanic upland / tropical plains / coast) contract-complete;
#   (5) Stage F's plains on the held zones (Titha's N/W plains and north lobe, Mon Alar's lowlands), then R108-1's sea-cliff
#       collapse (l3_sea_cliff_collapse_v1) on every coast.
echo "== STAGE H $G: through Stage D; the rest waits for the inputs above $(date +%H:%M:%S)"
