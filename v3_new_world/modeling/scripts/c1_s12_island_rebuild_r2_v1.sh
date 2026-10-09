#!/usr/bin/env bash
# The R108-4 three-island rebuild + the R110-1 spike grade + the R108-1 collapse on Karas Guran, Kethara and Kal Torith
# (the integrator, 2026-10-01; Agent M's prepared commands, audit F79). Every producer through the tracked runner.
#   1. inventory v3 (c1_island_inventory_fix_v1: the three rows re-measured, every other row byte-identical to v2)
#   2. Stage C v22 on KG and KE with inventory v3 and --island-contract-plain-pin (the candidate's kept-plain set; only the
#      island's cells change); Kal Torith: pin B = the candidate field (the rule keeps KT-ISL-019 plain) -> no Stage C / D
#   3. chain v6 on KG and KE (tag 20261001_r2): driver v36 with the tile plan (--sig-field-as the candidate field,
#      --tile-plan / --tile-plan-ref: only the island's tile re-rolls), then seam -> E -> F -> spike -> collapse -> integrity ->
#      QA -> plates -> review -> hill cap -> the 1,100 m gate; Kethara's tiles from the FINAL archive copy (F79)
#   4. chain v6 on Kal Torith (tag 20261001_c2): the spike grade + the collapse on its 20260929_r1 Stage F
#   5. archive top-up + registry
#   usage: bash c1_s12_island_rebuild_r2_v1.sh <scratchpad root>
cd "$(dirname "$0")"
SP="$1"; [ -n "$SP" ] || { echo "usage: $0 <scratchpad root>"; exit 2; }
RF="../intermediates/rf1"; AR="../intermediates/archive_s12_20260925"
T="python c1_tracked_run_v2.py --retries 2"
INV3="$RF/island_inventory_20261001_v3"
G="20261001_r2"
REGIONS="$RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json"
G5="--fjord-detail --fjord-detail-set rel=24:0;kvar=0;peakfit=1;t=50"
say() { echo "== $* $(date +%H:%M:%S)"; }
[ -d "$INV3" ] || { say "inventory v3"; $T --authority "R108-4 (ADQ-154 b); audit F70 / D35" --why "inventory v3: the three mis-classed islands re-measured, every other row frozen" \
  -- c1_island_inventory_fix_v1.py --inventory $RF/island_inventory_20260926_v2/inventory.json --areas $RF/island_areas_20261001_v2/island_areas.json --out "$INV3" 2>&1 | tail -n 2; }
[ -f "$INV3/inventory.json" ] || { say "inventory v3 missing: STOP"; exit 5; }
stagec() {  # slug part cand_field [fjord regions]
  local slug=$1 part=$2 cand=$3 fr=$4 FRARG=()
  [ -n "$fr" ] && FRARG=(--fjord-regions $RF/$fr)
  [ -d "$RF/uplift_field_${G}_$slug" ] && return 0
  say "Stage C v22 $slug"
  $T --authority "R108-4 (ADQ-154 b); R100-3 / R101-3 / R104-7 (the island contract); audit F79" --why "Stage C v22 for the three-island rebuild, $slug: inventory v3 + the candidate's kept-plain set pinned (only the island changes)" \
    -- l3_uplift_field_v22.py --slug $slug --part $RF/$part --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1 "${FRARG[@]}" \
       --lone-uplands --island-uplands --release-upland-passes --lc-sigma-km 45 --lc-k 3.0 --regions "$REGIONS" --region-env-sigma-km 60 \
       --island-contract "$INV3/inventory.json" --island-contract-lake-islands --island-contract-keep-fjord --island-contract-plain-share 0.225 --island-contract-region-taper \
       --island-contract-plain-pin "$RF/$cand/${slug}_uplift_table.json" --out "$RF/uplift_field_${G}_$slug" 2>&1 | tail -n 2
  [ -d "$RF/uplift_field_${G}_$slug" ] || { say "Stage C v22 $slug failed: STOP"; exit 5; }
}
rebuild() {  # slug cand_field tiles_src extra fr
  local slug=$1 cand=$2 src=$3 extra=$4 fr=$5 W="$SP/_work_rebuild_$slug"
  mkdir -p "$W"
  [ -f "$W/${slug}_plan_ref.json" ] || cp "$SP/agent_M/stageD/plan_ref_${slug}.json" "$W/${slug}_plan_ref.json"
  say "chain v6 $slug $G (driver v36 + the tile plan)"
  ROLLOUT_DRIVER=l3_mountain_lem_v36.py ROLLOUT_INVENTORY="$INV3/inventory.json" ROLLOUT_TILES_FROM="$src" ROLLOUT_FR="$fr" \
  ROLLOUT_EXTRA_D="$extra --sig-field-as $RF/$cand --tile-plan $W/${slug}_plan_rebuild.json --tile-plan-ref $W/${slug}_plan_ref.json" \
    bash c1_s12_rollout_v6.sh $slug $G "$W" > ../logs/rebuild_${slug}_${G}.log 2>&1
  grep -q "ROLLOUT $slug $G DONE" ../logs/rebuild_${slug}_${G}.log || { say "$slug did not print DONE: STOP"; tail -n 5 ../logs/rebuild_${slug}_${G}.log; exit 5; }
  grep "tiles to run" ../logs/rebuild_${slug}_${G}.log | tail -n 1
  say "$slug $G DONE"
}
stagec karas_guran partition_20260924_v17d_karas_guran uplift_field_20260929_v1_karas_guran ""
stagec kethara partition_20260924_v17d_kethara uplift_field_20260927_v1_kethara fjord_regions_20260927_v1_kethara
rebuild karas_guran uplift_field_20260929_v1_karas_guran "$AR/_work_rollout_karas_guran/karas_guran" "" ""
rebuild kethara uplift_field_20260927_v1_kethara "$AR/_work_refit_kethara__final_20261001/kethara" "$G5" fjord_regions_20260927_v1_kethara
say "chain v6 kal_torith 20261001_c2 (spike + collapse; pin B = the candidate field)"
ROLLOUT_FIELD=uplift_field_20260927_v1_kal_torith ROLLOUT_FR=fjord_regions_20260927_v1_kal_torith ROLLOUT_UPSTREAM_TAG=20260929_r1 \
  bash c1_s12_rollout_v6.sh kal_torith 20261001_c2 "$SP/_work_collapse2_kal_torith" > ../logs/collapse_kal_torith_20261001_c2.log 2>&1
grep -q "ROLLOUT kal_torith 20261001_c2 DONE" ../logs/collapse_kal_torith_20261001_c2.log || { say "kal_torith did not print DONE: STOP"; exit 5; }
$T --authority "R93-5; the standing preservation reflex" --why "archive top-up after the three-island rebuild (its tiles)" -- c1_archive_scratch_data_v1.py --src "$SP" --dest $AR 2>&1 | tail -n 1
$T --authority "R73-1; derivation 41" --why "registry refresh after the three-island rebuild" -- c1_generation_registry_v5.py 2>&1 | tail -n 1
say "ISLAND REBUILD COMPLETE"
