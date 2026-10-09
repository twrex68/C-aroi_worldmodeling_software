#!/usr/bin/env bash
# STAGE I DELTA CHAIN v1 (2026-10-01/02, R116-4 / ADQ-181 a; Agent N2): LP's two R13 fjords OPENED, then a DELTA stitch that
# re-runs only what LP touches. Built on a finished base stitch (c1_stageI_chain_v1.sh, e.g. 20261001_b1):
#   M  the mouth cut on the base's LP clip-coast completion (l3_fjord_mouth_v1: the channel at the shortest crossing, the land
#      graded to LP's fjord-coast profile) -> the integrity pass WINDOWED per mouth (D29) -> the splice v2 (--strict-zone: bit-exact
#      outside the mouth zones) -> the LP tail (routing QA v3, plates v4, review sites / plates, the R94 fjord review, hill cap v4,
#      the 1,100 m gate)
#   B  the manifest: the base's twelve sources with LP replaced (c1_stitch_delta_sources_v1)
#   C  the 65-km grid (whole; 2.5 min)
#   D  the master: its work SEEDED with the base's tiles whose dependency digest is unchanged (COPIED from the base generation,
#      never moved; c1_stitch_delta_seed_v1) -> c1_world_master_v1 --tiles all --finalize (re-verifies every seeded tile, computes
#      the LP-dependent ones) -> the replay of the tiles computed in this work
#   E  the map grid: seeded the same way against the new master (a map tile over unchanged master tiles keeps its digest) ->
#      --finalize -> the replay of the tiles computed here
#   F  the ledger v3 (--fjord-mouth: the sill-contract geometry for the bathymetry stage), the rechecks v3
#      (--require-fjords-connected), the plates v3 (+ the two mouth windows), the delta locality proof (c1_stitch_delta_compare_v1)
# Every producer through c1_tracked_run_v2, one at a time; rerun to resume (each step is skipped when its generation exists).
#
#   usage: bash c1_stageI_delta_chain_v1.sh <base tag, e.g. 20261001_b1> <new tag, e.g. 20261001_b2> <work root (C:, outside modeling)>
#   environment (optional): DELTA_WIDTH_KM (default 4 = the [PROPOSED] channel width; the integrator writes the author's pick),
#     DELTA_PUB (default S12_stitch_v2_b2), DELTA_STOP_AFTER (mouth | manifest | stitch65 | master | map32k),
#     DELTA_PROOFS=1 (rerun the stability / independence proofs on the new manifest; the base's are cited either way)
cd "$(dirname "$0")"
RF="../intermediates/rf1"
T="python c1_tracked_run_v2.py --retries 3"
BASE="$1"; TAG="$2"; WORK="$3"
[ -n "$BASE" ] && [ -n "$TAG" ] && [ -n "$WORK" ] || { echo "usage: $0 <base tag> <new tag> <work root>"; exit 2; }
W_KM="${DELTA_WIDTH_KM:-4}"
PUB="${DELTA_PUB:-S12_stitch_v2_b2}"
FM="${TAG}_fm"
AUTH="R116-4 (ADQ-181 a): LP's two R13 fjords opened with a natural mouth through the R12 sill; R13; R12; R107-7; D29; R114 (the base stitch)"
step() {
  echo "== START $1 $(date +%H:%M:%S)"
  shift
  "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|NOT FINALIZED|_OK|FINALIZED|REPLAY_DONE|RECHECKS|gates|SPLICE|GREEN|RED|DELTA_|SEED_|COMPUTED_|FAILED" | tail -12
  echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"
}
stop_after() { [ "${DELTA_STOP_AFTER:-}" = "$1" ] && { echo "== STOP after $1 (DELTA_STOP_AFTER)"; exit 0; }; }

# ---- the base -----------------------------------------------------------------------------------------------------------
BCC="${BASE}_cc"
BMAN="$RF/world_stitch_manifest_$BASE"; BS65="$RF/world_stitch_${BASE}_v2"; BMST="$RF/world_master_${BASE}_v1"
BMRP="$RF/world_master_replay_${BASE}_v1"; BMAP="$RF/world_raster_2km_${BASE}_v1"; BKRP="$RF/world_raster_2km_replay_${BASE}_v1"
BINT="$RF/drainage_integrity_${BCC}_lp"; BPART="partition_${BCC}_lp"
for g in "$BMAN" "$BS65" "$BMST" "$BMRP" "$BMAP" "$BKRP" "$BINT" "$RF/$BPART"; do
  [ -d "$g" ] || { echo "== MISSING base generation $g: the base stitch must be finished first"; exit 3; }
done
CC_DIRS=(--clip-coast "$RF/clip_coast_${BCC}_arisca_ulthwain" --clip-coast "$RF/clip_coast_${BCC}_lp" --clip-coast "$RF/clip_coast_${BCC}_karas_guran")
FIELD_ARGS=(--field "arisca_ulthwain=$RF/uplift_field_20260927_v1_arisca_ulthwain" --field "lp=$RF/uplift_field_20260927_v2_lp"
            --field "karas_guran=$RF/uplift_field_20261001_r2_karas_guran")
FLD="$RF/uplift_field_20260927_v2_lp"; SG="$RF/seam_grade_20260929_r1_lp"; GLA="$RF/glacial_20260929_r1_lp"
V17="$RF/heights_v17_20260929_r1_lp"; FR="$RF/fjord_regions_20260926_v2_lp"

# ---- M. the fjord mouths on LP ------------------------------------------------------------------------------------------
FMO="$RF/fjord_mouth_${TAG}_lp"; FPART="partition_${FM}_lp"; INT="$RF/drainage_integrity_${FM}_lp"
QA="$RF/routing_qa_${FM}_lp"; PL="$RF/plates_v17_${FM}_lp"; SITES="$RF/review_sites_${FM}_lp"; PLR="$RF/plates_review_${FM}_lp"
FRV="$RF/plates_fjord_review_${FM}_lp"; HCC="$RF/hill_cap_check_v4_${FM}_lp"; SCC="$RF/sea_cliff_check_v2_${FM}_lp"
[ -d "$FMO" ] || step "fjord_mouth_lp" $T --authority "$AUTH" \
  --why "R116-4: the two R13 fjord mouths on LP's base completion ($BCC), width $W_KM km" \
  -- l3_fjord_mouth_v1.py --slug lp --heights "$BINT/lp_elev_integrity.npy" --partition $BPART --fjord-regions "$FR" \
     --width-km "$W_KM" --expect-bodies 2 --out "$FMO" --out-partition "$RF/$FPART" --pub-dir S12_fjord_mouth
WARGS=()
if [ -d "$FMO" ]; then
  while read -r K Y0 X0 MID; do
    [ -n "$K" ] || continue
    WIN="$RF/drainage_integrity_${FM}_lp_w$K"
    [ -d "$WIN" ] || step "integrity_window_$MID" $T --authority "the fidelity specification point 8; R12; ADQ-109 (a); R116-4; D29 (why windowed)" \
      --why "drainage integrity v4 WINDOWED on the fjord mouth $MID (lp), origin $Y0 $X0" \
      -- l3_drainage_integrity_v4.py --slug lp --heights "$FMO/lp_window_$MID.npy" --origin $Y0 $X0 --partition $FPART --field "$FLD" --out "$WIN"
    WARGS+=(--window "$WIN")
  done < <(python -c "import json,sys; [print(w['label'], *w['origin'], w['gazetteer_id']) for w in json.load(open(sys.argv[1]))['windows']]" "$FMO/report.json" | tr -d '\r')
fi
[ -d "$INT" ] || [ ! -d "$FMO" ] || step "splice_lp" $T --authority "R116-4; D29" \
  --why "LP with its fjord mouths: the base integrity everywhere, the windowed integrity in the mouth zones (strict zone)" \
  -- l3_clip_coast_splice_v2.py --slug lp --base "$BINT" --clip "$FMO" "${WARGS[@]}" --strict-zone --out "$INT"
[ -d "$QA" ] || [ ! -d "$INT" ] || step "routingQA_lp" $T --authority "the fidelity specification points 6, 7, 8, 13; R116-4" --why "routing QA v3 of LP with its fjord mouths" \
  -- c1_terrain_routing_qa_v3.py --slug lp --heights "$INT/lp_elev_integrity.npy" --partition $FPART --lem "$SG" --field "$FLD" \
     --sinks "$INT/lp_integrity_sinks.npy" --basins "$INT/lp_integrity_basins.npy" --out "$QA"
[ -d "$PL" ] || [ ! -d "$INT" ] || step "plates_lp" $T --authority "R93-R106; R116-4" --why "sheet plates of LP with its fjord mouths" \
  -- plates_sheet_build_v4.py --slug lp --v17 "$V17" --lem "$SG" --glacial "$GLA" --field "$FLD" --heights "$INT/lp_elev_integrity.npy" --pub-dir S12_fjord_mouth --out "$PL"
[ -d "$SITES" ] || [ ! -d "$INT" ] || step "review_sites_lp" $T --authority "the fidelity specification point 13" --why "review sites of LP with its fjord mouths" \
  -- c1_review_sites_v1.py --slug lp --field "$FLD" --v17 "$V17" --integrity "$INT" --partition $FPART --out "$SITES"
if [ -d "$SITES" ] && [ ! -d "$PLR" ]; then
  CROPS=()
  while IFS= read -r line; do line="${line%$'\r'}"; [ -n "$line" ] && CROPS+=(--crop "$line"); done < "$SITES/crops.txt"
  step "plates_review_lp" $T --authority "the fidelity specification point 13" --why "review crops of LP with its fjord mouths" \
    -- plates_review_v2.py --slug lp --heights "$INT/lp_elev_integrity.npy" --partition $FPART --out "$PLR" \
       --title "lp ${FM}: the R116-4 fjord mouths on the base completion ${BCC}" "${CROPS[@]}"
fi
[ -d "$FRV" ] || [ ! -d "$INT" ] || step "plates_fjord_review_lp" $T --authority "R94, R95; R116-4" --why "R94 fjord review of LP with its fjord mouths" \
  -- plates_fjord_review_v1.py --slug lp --origin 0 0 --field "$FLD" --regions "$FR" --start "$SG/lp_lem_start.npy" --lem "$SG/lp_lem.npy" \
     --glacial "$GLA/lp_glacial.npy" --final "$INT/lp_elev_integrity.npy" --partition $FPART --out "$FRV" \
     --crop 560 3380 260 560 --km-px 0.9 --transect "E-W 700|700|3420|700|3900" --transect "E-W 880|880|3500|880|3980" \
     --transect "E-W 1000|1000|3300|1000|3760" --title "lp ${FM}: the R94 fjord upland with the R116-4 fjord mouths"
[ -d "$HCC" ] || [ ! -d "$INT" ] || step "hill_cap_check_v4_lp" $T --authority "audit D27 / F40, D28 / F44" --why "the D27/D28 measure on LP with its fjord mouths" \
  -- _s12_patchers/scratch_2026-09-26/hill_cap_check_v4.py --slug lp --field "$FLD" --partition $FPART --lem "$SG" --integrity "$INT" --out "$HCC"
[ -d "$SCC" ] || [ ! -d "$INT" ] || step "sea_cliff_check_lp" $T --authority "R107-7; R108-1" --why "the 1,100 m gate on LP with its fjord mouths" \
  -- c1_sea_cliff_check_v2.py --slug lp --heights "$INT/lp_elev_integrity.npy" --partition $FPART --out "$SCC"
[ -d "$SCC" ] && [ -d "$HCC" ] && [ -d "$QA" ] && [ -d "$FRV" ] || { echo "== MOUTH STEP NOT DONE: rerun the chain"; exit 4; }
stop_after mouth

# ---- B. the manifest: the base's sources, LP replaced --------------------------------------------------------------------
MAN="$RF/world_stitch_manifest_$TAG"
SRC=()
while IFS= read -r line; do line="${line%$'\r'}"; [ -n "$line" ] && SRC+=(--source "$line"); done \
  < <(python c1_stitch_delta_sources_v1.py --base-manifest "$BMAN" --replace "lp=$INT|$RF/$FPART")
[ "${#SRC[@]}" -eq 24 ] || { echo "== SOURCES: expected 12, got $(( ${#SRC[@]} / 2 ))"; exit 4; }
[ -d "$MAN" ] || step "manifest" $T --authority "$AUTH" --why "the delta stitch's inputs: the base $BASE's sources with LP's fjord mouths" \
  -- c1_stitch_manifest_v1.py --tag $TAG --out "$MAN" "${SRC[@]}"
stop_after manifest
# ---- C. the 65-km grid ----------------------------------------------------------------------------------------------------
S65="$RF/world_stitch_${TAG}_v2"
[ -d "$S65" ] || [ ! -d "$MAN" ] || step "stitch65" $T --authority "$AUTH; ADQ-29 (c); R44 / R108-2" --why "the 65-km grid and the relief set with LP's fjord mouths" \
  -- c1_world_stitch_v2.py --manifest "$MAN" --out "$S65"
stop_after stitch65
# ---- D. the master: seeded, resumed, replayed ----------------------------------------------------------------------------
MW="$WORK/master_$TAG"; MST="$RF/world_master_${TAG}_v1"; MRP="$RF/world_master_replay_${TAG}_v1"
if [ ! -d "$MST" ] && [ -d "$S65" ]; then
  [ -f "$MW/seed_report_master.json" ] || step "seed_master" $T --authority "$AUTH; WORLD_STITCH_INSTRUCTIONS §5 (resume on the dependency digest)" \
    --why "seed the delta master's work with the base $BASE's tiles whose digest is unchanged (copied)" \
    -- c1_stitch_delta_seed_v1.py --grid master --base "$BMST" --manifest "$MAN" --work "$MW"
  step "master" $T --authority "$AUTH; R51-5" --why "the delta master: seeded tiles re-verified and reused, the LP-dependent tiles computed" \
    -- c1_world_master_v1.py --manifest "$MAN" --work "$MW" --out "$MST" --tiles all --finalize
fi
if [ -d "$MST" ] && [ ! -d "$MRP" ]; then
  python c1_stitch_delta_seed_v1.py --grid master --base "$BMST" --work "$MW" --list-computed
  CT="$(tr -d '\r\n' < "$MW/computed_master.txt")"
  [ -n "$CT" ] && step "master_replay" $T --authority "WORLD_STITCH_INSTRUCTIONS §10" --why "the delta master's computed tiles recomputed in a separate process" \
    -- c1_world_master_v1.py --manifest "$MAN" --work "$MW" --replay --tiles "$CT" --out "$MRP"
fi
stop_after master
# ---- E. the map grid: seeded, resumed, replayed --------------------------------------------------------------------------
KW="$WORK/map32k_$TAG"; MAP="$RF/world_raster_2km_${TAG}_v1"; KRP="$RF/world_raster_2km_replay_${TAG}_v1"
if [ ! -d "$MAP" ] && [ -d "$MRP" ]; then
  [ -f "$KW/seed_report_map32k.json" ] || step "seed_map32k" $T --authority "$AUTH" \
    --why "seed the delta map grid's work with the base $BASE's map tiles whose master-derived digest is unchanged (copied)" \
    -- c1_stitch_delta_seed_v1.py --grid map32k --base "$BMAP" --master "$MST" --work "$KW"
  step "map32k" $T --authority "$AUTH; R51-5; R114-2" --why "the delta map grid: seeded tiles re-verified, the changed ones aggregated" \
    -- c1_world_raster_2km_v1.py --master "$MST" --work "$KW" --out "$MAP" --tiles all --finalize
fi
if [ -d "$MAP" ] && [ ! -d "$KRP" ]; then
  python c1_stitch_delta_seed_v1.py --grid map32k --base "$BMAP" --work "$KW" --list-computed
  CK="$(tr -d '\r\n' < "$KW/computed_map32k.txt")"
  [ -n "$CK" ] && step "map32k_replay" $T --authority "WORLD_STITCH_INSTRUCTIONS §10" --why "the delta map grid's computed tiles recomputed in a separate process" \
    -- c1_world_raster_2km_v1.py --master "$MST" --work "$KW" --replay --tiles "$CK" --out "$KRP"
fi
stop_after map32k
# ---- F. proofs, ledger v3, rechecks v3, plates v3, the delta locality proof ------------------------------------------------
PROOF_ARGS=(--proof "$BMRP/replay_report.json" --proof "$BKRP/replay_report.json")
for pf in "$MRP/replay_report.json" "$KRP/replay_report.json" "$RF/stitch_stability_${BASE}_v1.json" "$RF/stitch_independence_${BASE}_v1.json"; do
  [ -f "$pf" ] && PROOF_ARGS+=(--proof "$pf")
done
if [ -n "${DELTA_PROOFS:-}" ] && [ -d "$MAP" ]; then
  [ -f "$RF/stitch_stability_${TAG}_v1.json" ] || step "proof_stability" $T --authority "WORLD_STITCH_INSTRUCTIONS §11.4" --why "tile independence etc. on the delta manifest" \
    -- test_stitch_stability_v1.py --manifest "$MAN" --work "$WORK/stability_$TAG" --out "$RF/stitch_stability_${TAG}_v1.json"
  [ -f "$RF/stitch_stability_${TAG}_v1.json" ] && PROOF_ARGS+=(--proof "$RF/stitch_stability_${TAG}_v1.json")
fi
LED="$RF/connectivity_ledger_${TAG}_v3"
[ -d "$LED" ] || [ ! -d "$MAP" ] || step "ledger" $T --authority "$AUTH; R12; R15-3; R42-1; R109-1" --why "the connectivity ledger v3 with the fjord-mouth sill geometry" \
  -- c1_connectivity_ledger_v3.py --manifest "$MAN" --stitch65 "$S65" "${CC_DIRS[@]}" --fjord-mouth "$FMO" --out "$LED"
RCK="$RF/stitch_rechecks_${TAG}_v3"
[ -d "$RCK" ] || [ ! -d "$LED" ] || step "rechecks" $T --authority "$AUTH" --why "the delta stitch integrity report; the fjords required open" \
  -- c1_stitch_rechecks_v3.py --manifest "$MAN" --stitch65 "$S65" --master "$MST" --map32k "$MAP" --ledger "$LED" \
     "${FIELD_ARGS[@]}" "${PROOF_ARGS[@]}" --require-fjords-connected --out "$RCK"
PLT="$RF/plates_stitch_${TAG}_v3"
if [ -d "$RCK" ] && [ ! -d "$PLT" ]; then
  SITE_ARGS=()
  while read -r MID LA LO; do [ -n "$MID" ] && SITE_ARGS+=(--site "${MID}=${LA},${LO}"); done \
    < <(python -c "import json,sys; [print(m['id'], *m['threshold']['crest_latlon']) for m in json.load(open(sys.argv[1]))['mouths']]" "$FMO/report.json" | tr -d '\r')
  step "plates" $T --authority "$AUTH" --why "review plates of the delta stitch (+ the fjord mouths)" \
    -- plates_stitch_v3.py --master "$MST" --map32k "$MAP" --stitch65 "$S65" --ledger "$LED" --rechecks "$RCK" "${CC_DIRS[@]}" \
       "${SITE_ARGS[@]}" --pub-dir "$PUB" --out "$PLT"
fi
DLT="$RF/stitch_delta_${TAG}_v1"
[ -d "$DLT" ] || [ ! -d "$PLT" ] || step "delta_compare" $T --authority "$AUTH" --why "the delta locality proof: $TAG differs from $BASE only at the fjord mouths" \
  -- c1_stitch_delta_compare_v1.py --slug lp --fjord-mouth "$FMO" --base-sheet "$BINT" --new-sheet "$INT" \
     --base-partition "$RF/$BPART" --new-partition "$RF/$FPART" --base-master "$BMST" --new-master "$MST" \
     --base-map "$BMAP" --new-map "$MAP" --base-stitch65 "$BS65" --new-stitch65 "$S65" --out "$DLT"
if [ -d "$DLT" ]; then echo "== STAGE I DELTA $TAG DONE $(date +%H:%M:%S)"; else echo "== STAGE I DELTA $TAG NOT DONE: rerun the chain to resume $(date +%H:%M:%S)"; exit 4; fi
