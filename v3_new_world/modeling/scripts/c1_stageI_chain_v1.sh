#!/usr/bin/env bash
# STAGE I CHAIN v1 (2026-10-01, R114; Agent N): THE BASE STITCH -- the clip-coast completions (R114-6) -> the input
# manifest and contracts -> the 65-km physics grid (+ physics mask v2, caps, relief set) -> the detailed master tiles
# (93,368 x 43,766) -> its independent replay -> the 32,768 x 15,360 map grid derived from the master -> its replay ->
# the connectivity ledger v2 -> the rechecks / integrity report -> the plates. Every producer through c1_tracked_run_v2;
# one tracked run at a time; rerun the chain to resume (every step is skipped when its generation exists; the master and
# map steps resume their committed tiles from <work> by dependency digest).
#
#   usage: bash c1_stageI_chain_v1.sh <tag, e.g. 20261002_v1> <work root on the same volume, e.g. a scratchpad folder>
#   environment (optional): STAGEI_CC_TAG (default <tag>_cc: the clip-coast sheets' generation tag), STAGEI_PUB
#     (default S12_stitch_v2_base), STAGEI_SKIP_CC=1 (the completions already exist), STAGEI_PROOFS=1 (also run the
#     stability / independence proofs as tracked runs), STAGEI_STOP_AFTER (cc | manifest | stitch65 | master | map32k)
cd "$(dirname "$0")"
RF="../intermediates/rf1"
T="python c1_tracked_run_v2.py --retries 3"
TAG="$1"; WORK="$2"
[ -n "$TAG" ] && [ -n "$WORK" ] || { echo "usage: $0 <tag> <work root>"; exit 2; }
CC_TAG="${STAGEI_CC_TAG:-${TAG}_cc}"
PUB="${STAGEI_PUB:-S12_stitch_v2_base}"
INV="$RF/island_inventory_20261001_v3/inventory.json"
AUTH="R114 (batch 27: R114-1 verify the polar rules, R114-2 the 32k map, R114-4 Polnaria's drawing wins, R114-5 the off-grid tip, R114-6 the clip coasts, R114-7 land-only, R114-8 ANY + fractions, R114-9 the relief set, R114-10 the base stitch first); WORLD_STITCH_INSTRUCTIONS"
step() {
  echo "== START $1 $(date +%H:%M:%S)"
  shift
  "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|NOT FINALIZED|_OK|FINALIZED|REPLAY_DONE|RECHECKS|gates|SPLICE|CLIP_COAST|GREEN|RED|committed in|FAILED" | tail -12
  echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"
}
stop_after() { [ "${STAGEI_STOP_AFTER:-}" = "$1" ] && { echo "== STOP after $1 (STAGEI_STOP_AFTER)"; exit 0; }; }

# ---- the inputs: audit F80 (the eleven sheets' final candidates) and F81 (the Farhold group) ---------------------------
declare -A GEN=( [alturasia]=drainage_integrity_20261001_c2_alturasia [ela_tarem]=drainage_integrity_20261001_c2_ela_tarem
  [kal_torith]=drainage_integrity_20261001_c2_kal_torith [kal_ushar]=drainage_integrity_20261001_c1_kal_ushar
  [kethara]=drainage_integrity_20261001_r2_kethara [maris]=drainage_integrity_20261001_c1_maris
  [sironia]=drainage_integrity_20260929_r1_sironia [polnaria]=drainage_integrity_20260929_v1_polnaria
  [farhold_group]=drainage_integrity_20261001_v2_farhold_group
  [arisca_ulthwain]=drainage_integrity_20261001_c2_arisca_ulthwain [lp]=drainage_integrity_20261001_c2_lp
  [karas_guran]=drainage_integrity_20261001_r2_karas_guran )
declare -A PART=( [alturasia]=partition_20260924_v17d_alturasia [ela_tarem]=partition_20260925_v17e_ela_tarem
  [kal_torith]=partition_20260924_v17d_kal_torith [kal_ushar]=partition_20260925_v17e_kal_ushar
  [kethara]=partition_20260924_v17d_kethara [maris]=partition_20260924_v17d_maris [sironia]=partition_20260924_v17b_sironia
  [polnaria]=partition_20260925_v17e_polnaria [farhold_group]=partition_20261001_v2_farhold_group
  [arisca_ulthwain]=partition_20260924_v17d_arisca_ulthwain [lp]=partition_20260924_v17d_lp
  [karas_guran]=partition_20260924_v17d_karas_guran )

# ---- A. the clip-coast completions (R114-6), each sheet: clip coast -> windowed integrity per island -> splice -> chain
#         v6's tail (routing QA v3, plates v4, review sites / plates, [fjord review], hill cap v4, the 1,100 m gate) ---------
#   slug | F80 tag | islands | Stage C field | seam grade (the --lem of the tail) | glacial | heights_v17 | fjord regions
CC_SHEETS=(
  "arisca_ulthwain|20261001_c2|ARISCA_ULTHWAIN-ISL-045,ARISCA_ULTHWAIN-ISL-058|uplift_field_20260927_v1_arisca_ulthwain|seam_grade_20260929_r1_arisca_ulthwain|glacial_20260929_r1_arisca_ulthwain|heights_v17_20260929_r1_arisca_ulthwain|fjord_regions_20260927_v1_arisca_ulthwain"
  "lp|20261001_c2|LP-ISL-141|uplift_field_20260927_v2_lp|seam_grade_20260929_r1_lp|glacial_20260929_r1_lp|heights_v17_20260929_r1_lp|"
  "karas_guran|20261001_r2|KARAS_GURAN-ISL-017|uplift_field_20261001_r2_karas_guran|seam_grade_20261001_r2_karas_guran|glacial_20261001_r2_karas_guran|heights_v17_20261001_r2_karas_guran|"
)
CC_DIRS=()
FIELD_ARGS=()   # the rechecks' R114-1 polar verification needs each completed sheet's Stage C field (the splice's
                # PROVENANCE names none); the F80 / F81 sheets' fields are found from their own PROVENANCE
for row in "${CC_SHEETS[@]}"; do
  IFS='|' read -r slug BT ISL FLD SG GLA V17 FR <<< "$row"
  FIELD_ARGS+=(--field "$slug=$RF/$FLD")
  CCO="$RF/clip_coast_${CC_TAG}_$slug"; CCP="partition_${CC_TAG}_$slug"; INT="$RF/drainage_integrity_${CC_TAG}_$slug"
  QA="$RF/routing_qa_${CC_TAG}_$slug"; PL="$RF/plates_v17_${CC_TAG}_$slug"; SITES="$RF/review_sites_${CC_TAG}_$slug"
  PLR="$RF/plates_review_${CC_TAG}_$slug"; FRV="$RF/plates_fjord_review_${CC_TAG}_$slug"; HCC="$RF/hill_cap_check_v4_${CC_TAG}_$slug"
  SCC="$RF/sea_cliff_check_v2_${CC_TAG}_$slug"
  CC_DIRS+=(--clip-coast "$CCO")
  if [ -z "$STAGEI_SKIP_CC" ]; then
    [ -d "$CCO" ] || step "clip_coast_$slug" $T --authority "R114-6 (ADQ-169: all four clip seams completed as R107-2 did); R107-2; R109-4; R107-7; R106-4" \
      --why "the clip-coast completion of $ISL on $slug's F80 candidate ($BT): an inward natural coast, the sea identity, the shore graded to the island's own natural coasts" \
      -- l3_clip_coast_v1.py --slug $slug --heights "$RF/drainage_integrity_${BT}_$slug/${slug}_elev_integrity.npy" --partition ${PART[$slug]} \
         --islands "$ISL" --inventory "$INV" --out "$CCO" --out-partition "$RF/$CCP" --pub-dir S12_clip_coast
    WARGS=()
    k=0
    for gid in ${ISL//,/ }; do
      k=$((k + 1))
      WIN="$RF/drainage_integrity_${CC_TAG}_${slug}_w$k"   # short names: Windows MAX_PATH (260) bit the long form in scratch
      [ -d "$CCO" ] || continue
      read -r Y0 X0 < <(python -c "import json,sys; w=[w for w in json.load(open(sys.argv[1]))['windows'] if w['gazetteer_id']==sys.argv[2]][0]; print(*w['origin'])" "$CCO/report.json" "$gid")
      [ -d "$WIN" ] || step "integrity_window_$gid" $T --authority "the fidelity specification point 8; R12; ADQ-109 (a); R114-6; D29 (why windowed)" \
        --why "drainage integrity v4 WINDOWED on the completed island $gid ($slug), origin $Y0 $X0" \
        -- l3_drainage_integrity_v4.py --slug $slug --heights "$CCO/${slug}_window_$gid.npy" --origin $Y0 $X0 --partition $CCP --field "$RF/$FLD" --out "$WIN"
      WARGS+=(--window "$WIN")
    done
    [ -d "$INT" ] || [ ! -d "$CCO" ] || step "splice_$slug" $T --authority "R114-6; D29" --why "the completed $slug: the F80 integrity output everywhere, the windowed integrity on the completed islands" \
      -- l3_clip_coast_splice_v1.py --slug $slug --base "$RF/drainage_integrity_${BT}_$slug" --clip "$CCO" "${WARGS[@]}" --out "$INT"
    [ -d "$QA" ] || [ ! -d "$INT" ] || step "routingQA_$slug" $T --authority "the fidelity specification points 6, 7, 8, 13" --why "routing QA v3 of the clip-coast completion, $slug" \
      -- c1_terrain_routing_qa_v3.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $CCP --lem "$RF/$SG" --field "$RF/$FLD" \
         --sinks "$INT/${slug}_integrity_sinks.npy" --basins "$INT/${slug}_integrity_basins.npy" --out "$QA"
    [ -d "$PL" ] || [ ! -d "$INT" ] || step "plates_$slug" $T --authority "R93-R106; R114-6" --why "sheet plates of the clip-coast completion, $slug" \
      -- plates_sheet_build_v4.py --slug $slug --v17 "$RF/$V17" --lem "$RF/$SG" --glacial "$RF/$GLA" --field "$RF/$FLD" --heights "$INT/${slug}_elev_integrity.npy" --pub-dir S12_clip_coast --out "$PL"
    [ -d "$SITES" ] || [ ! -d "$INT" ] || step "review_sites_$slug" $T --authority "the fidelity specification point 13" --why "review sites of the clip-coast completion, $slug" \
      -- c1_review_sites_v1.py --slug $slug --field "$RF/$FLD" --v17 "$RF/$V17" --integrity "$INT" --partition $CCP --out "$SITES"
    if [ -d "$SITES" ] && [ ! -d "$PLR" ]; then
      CROPS=()
      while IFS= read -r line; do line="${line%$'\r'}"; [ -n "$line" ] && CROPS+=(--crop "$line"); done < "$SITES/crops.txt"
      step "plates_review_$slug" $T --authority "the fidelity specification point 13" --why "review crops of the clip-coast completion, $slug" \
        -- plates_review_v2.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $CCP --out "$PLR" \
           --title "$slug ${CC_TAG}: the clip-coast completion (R114-6) on the F80 candidate ${BT}" "${CROPS[@]}"
    fi
    if [ -n "$FR" ]; then
      [ -d "$FRV" ] || [ ! -d "$INT" ] || step "plates_fjord_review_$slug" $T --authority "R94, R95" --why "R94 fjord review of the clip-coast completion, $slug" \
        -- plates_fjord_review_v1.py --slug $slug --origin 0 0 --field "$RF/$FLD" --regions "$RF/$FR" --start "$RF/$SG/${slug}_lem_start.npy" --lem "$RF/$SG/${slug}_lem.npy" \
           --glacial "$RF/$GLA/${slug}_glacial.npy" --final "$INT/${slug}_elev_integrity.npy" --partition $CCP --out "$FRV" --title "$slug ${CC_TAG}: the clip-coast completion"
    fi
    [ -d "$HCC" ] || [ ! -d "$INT" ] || step "hill_cap_check_v4_$slug" $T --authority "audit D27 / F40, D28 / F44" --why "the D27/D28 measure on the clip-coast completion, $slug" \
      -- _s12_patchers/scratch_2026-09-26/hill_cap_check_v4.py --slug $slug --field "$RF/$FLD" --partition $CCP --lem "$RF/$SG" --integrity "$INT" --out "$HCC"
    [ -d "$SCC" ] || [ ! -d "$INT" ] || step "sea_cliff_check_$slug" $T --authority "R107-7; R108-1" --why "the 1,100 m gate on the clip-coast completion, $slug" \
      -- c1_sea_cliff_check_v2.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $CCP --out "$SCC"
    [ -d "$SCC" ] && [ -d "$HCC" ] && [ -d "$QA" ] || { echo "== CLIP COAST $slug NOT DONE: rerun the chain"; exit 4; }
  fi
  GEN[$slug]="drainage_integrity_${CC_TAG}_$slug"; PART[$slug]="$CCP"
done
stop_after cc

# ---- B. the manifest and contracts --------------------------------------------------------------------------------------
MAN="$RF/world_stitch_manifest_$TAG"
SRC=()
for slug in alturasia arisca_ulthwain ela_tarem kal_torith kal_ushar karas_guran kethara lp maris sironia polnaria farhold_group; do
  SRC+=(--source "$slug=${GEN[$slug]}:${PART[$slug]}")
done
[ -d "$MAN" ] || step "manifest" $T --authority "$AUTH" --why "freeze the base stitch inputs (F80 / F81 + the clip-coast completions), the grids, ownership, field schema, resampling contract and tile dependencies" \
  -- c1_stitch_manifest_v1.py --tag $TAG --out "$MAN" "${SRC[@]}"
stop_after manifest
# ---- C. the 65-km physics grid ------------------------------------------------------------------------------------------
S65="$RF/world_stitch_${TAG}_v2"
[ -d "$S65" ] || [ ! -d "$MAN" ] || step "stitch65" $T --authority "$AUTH; ADQ-29 (c); R44 / R108-2" --why "the 65-km physics grid, physics mask v2, caps, pockets, the relief set (R114-9)" \
  -- c1_world_stitch_v2.py --manifest "$MAN" --out "$S65"
stop_after stitch65
# ---- D. the detailed master + its independent replay -------------------------------------------------------------------
MST="$RF/world_master_${TAG}_v1"
[ -d "$MST" ] || [ ! -d "$S65" ] || step "master" $T --authority "$AUTH; R51-5 (the detailed master)" --why "the base stitch on the detailed master layout (1,012 tiles), checkpointed; rerun to resume" \
  -- c1_world_master_v1.py --manifest "$MAN" --work "$WORK/master_$TAG" --out "$MST" --tiles all --finalize
MRP="$RF/world_master_replay_${TAG}_v1"
[ -d "$MRP" ] || [ ! -d "$MST" ] || step "master_replay" $T --authority "WORLD_STITCH_INSTRUCTIONS §10 (independent replay of every numeric tile)" --why "the master tiles recomputed in a separate process and compared bit-for-bit" \
  -- c1_world_master_v1.py --manifest "$MAN" --work "$WORK/master_$TAG" --replay --tiles all --out "$MRP"
stop_after master
# ---- E. the 32,768 x 15,360 map grid (derived from the master) + its replay -------------------------------------------
MAP="$RF/world_raster_2km_${TAG}_v1"
[ -d "$MAP" ] || [ ! -d "$MRP" ] || step "map32k" $T --authority "$AUTH; R51-5; R114-2" --why "the 32k world map grid by exact area-overlap aggregation of the master (128 tiles)" \
  -- c1_world_raster_2km_v1.py --master "$MST" --work "$WORK/map32k_$TAG" --out "$MAP" --tiles all --finalize
KRP="$RF/world_raster_2km_replay_${TAG}_v1"
[ -d "$KRP" ] || [ ! -d "$MAP" ] || step "map32k_replay" $T --authority "WORLD_STITCH_INSTRUCTIONS §10" --why "the map tiles recomputed in a separate process and compared bit-for-bit" \
  -- c1_world_raster_2km_v1.py --master "$MST" --work "$WORK/map32k_$TAG" --replay --out "$KRP"
stop_after map32k
# ---- (optional) the stability / independence proofs on this manifest, cited by the rechecks -----------------------------
PROOF_ARGS=(--proof "$MRP/replay_report.json" --proof "$KRP/replay_report.json")
if [ -n "${STAGEI_PROOFS:-}" ] && [ -d "$KRP" ]; then
  [ -f "$RF/stitch_stability_${TAG}_v1.json" ] || step "proof_stability" $T --authority "WORLD_STITCH_INSTRUCTIONS §11.4" --why "tile independence, interrupt-resume, corrupt / missing refusal, changed dependency" \
    -- test_stitch_stability_v1.py --manifest "$MAN" --work "$WORK/stability_$TAG" --out "$RF/stitch_stability_${TAG}_v1.json"
  [ -f "$RF/stitch_independence_${TAG}_v1.json" ] || step "proof_independence" $T --authority "WORLD_STITCH_INSTRUCTIONS §10" --why "tile independence on the rotated / two-source / group-frame / 0-360 cases" \
    -- test_stitch_independence_more_v1.py --manifest "$MAN" --out "$RF/stitch_independence_${TAG}_v1.json"
fi
for pf in "$RF/stitch_stability_${TAG}_v1.json" "$RF/stitch_independence_${TAG}_v1.json"; do
  [ -f "$pf" ] && PROOF_ARGS+=(--proof "$pf")
done
# ---- F. the ledger, the rechecks, the plates ---------------------------------------------------------------------------
LED="$RF/connectivity_ledger_${TAG}_v2"
[ -d "$LED" ] || [ ! -d "$KRP" ] || step "ledger" $T --authority "$AUTH; R12; R15-3; R42-1; R109-1" --why "the connectivity ledger v2 and feature records (the bathymetry interface)" \
  -- c1_connectivity_ledger_v2.py --manifest "$MAN" --stitch65 "$S65" "${CC_DIRS[@]}" --out "$LED"
RCK="$RF/stitch_rechecks_${TAG}_v2"
[ -d "$RCK" ] || [ ! -d "$LED" ] || step "rechecks" $T --authority "$AUTH; the architecture §I (rechecks)" --why "the base stitch integrity report (WORLD_STITCH_INSTRUCTIONS §10 gate groups)" \
  -- c1_stitch_rechecks_v2.py --manifest "$MAN" --stitch65 "$S65" --master "$MST" --map32k "$MAP" --ledger "$LED" \
     "${FIELD_ARGS[@]}" "${PROOF_ARGS[@]}" --out "$RCK"
PLT="$RF/plates_stitch_${TAG}_v2"
[ -d "$PLT" ] || [ ! -d "$RCK" ] || step "plates" $T --authority "$AUTH" --why "review plates of the base stitch" \
  -- plates_stitch_v2.py --master "$MST" --map32k "$MAP" --stitch65 "$S65" --ledger "$LED" --rechecks "$RCK" "${CC_DIRS[@]}" --pub-dir "$PUB" --out "$PLT"
if [ -d "$PLT" ]; then echo "== STAGE I BASE STITCH $TAG DONE $(date +%H:%M:%S)"; else echo "== STAGE I $TAG NOT DONE: rerun the chain to resume $(date +%H:%M:%S)"; exit 4; fi
