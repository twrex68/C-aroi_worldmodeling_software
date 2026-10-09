#!/usr/bin/env bash
# S12 ROLLOUT chain v6 (2026-10-01, R110-1 / audit F74): chain v5 + the SPIKE GRADE after Stage F, before the collapse
#   (l3_spike_grade_v1: a 1-3-cell group standing > 1,100 m above its whole ring, outside the range / lone stamps, is replaced by
#   the harmonic grade of its neighbours -- 'flatten and grade to neighbours', ADQ-159). v5's text follows.
# S12 ROLLOUT chain v5 (2026-10-01, R108-1 / audit F72): chain v4 + the SEA-CLIFF COLLAPSE after Stage F (l3_sea_cliff_collapse_v1:
#   where a water-facing drop exceeds 1,100 m (R107-7) the shore falls to the limit with a 35 deg talus back to the ground; sea
#   coasts, fjord sides, lake shores), the integrity pass on the collapsed array, the 1,100 m GATE on the final surface
#   (c1_sea_cliff_check_v2), ROLLOUT_UPSTREAM_TAG (reuse an existing candidate's mountain_lem / seam_grade / glacial / heights_v17
#   folders by their tag -- with ROLLOUT_FIELD / ROLLOUT_FR for its field and fjord regions -- and write the collapse onward under
#   the new tag: the collapse-only refit), ROLLOUT_INVENTORY (the island contract's inventory, R108-4), and the plates to
#   S12_rollout_v3. v4's text follows.
# S12 ROLLOUT chain v4 (2026-09-29 23:3x, audit F66): chain v3m + the POLNARIA SET (Agent J): every producer that touches the sheet
#   geometry in a new version reading it through `cearoi_s12_sheet_geom_v1` (the affine path bit-exact for the ten sheets, the
#   azimuthal-equidistant path for Polnaria): Stage C v21, driver v34 (on v33), seam grade v4, glacial v3, plains v7, integrity
#   v4, routing QA v3, plates v4, review plates v2, hill-cap check v4; unchanged: fjord regions v3, review sites v1, the fjord
#   review v1. Every new version replays its predecessor's tracked output byte-for-byte on Alturasia (and Stage C on Kal
#   Torith). v3m's text follows; usage and environment as v3m (ROLLOUT_ISO, ROLLOUT_DRIVER (default v34), ...).
# S12 ROLLOUT chain v3m (2026-09-29 15:xx, R106-5): chain v3 + the ROLLOUT_ISO override (--iso-mode), written as a SEPARATE
#   file because v3 was in use by running chains. Maris runs "coarse" (the coarser-axis isotropic resample, 0.63 km) by the
#   author's word ("lets do that and run the .63 isotropic"); every other sheet keeps R93-4's finer-axis "fine". The v3 text:
# S12 ROLLOUT chain v3 (2026-09-29 11:xx, R106): v2 + driver v32 `--hill-headroom` (R106-1 / ADQ-135 a, every sheet), the
#   small-cell case on the small-cell sheets (R105; Kal Torith, Sironia, Maris), the SEAM GRADE producer between Stage D
#   and Stage E (R106-2 / R106-4: plateaus and cliffs grade into the land; range fronts MEASURED, NOT GRADED until the
#   author answers ADQ-137), the plates published to S12_rollout_v2, and the REFIT mode (R106-3): ROLLOUT_FIELD / ROLLOUT_FR
#   reuse a finished sheet's field and fjord regions, ROLLOUT_TILES_FROM seeds the fresh work folder from that sheet's
#   ARCHIVED Stage D tiles (copied, never `--work` at the archive) so only the tiles whose signature changed re-run.
#   usage: bash c1_s12_rollout_v6.sh <slug> <generation tag, e.g. 20260929_v1> <fresh work root>
#   environment (all optional): ROLLOUT_ISO (fine|coarse, default fine), ROLLOUT_DRIVER (default l3_mountain_lem_v32.py),
#     ROLLOUT_HH (default "margin=150;sloc=30"), ROLLOUT_SC (default "split=pos;lo=4;rtex=1.0;acc=6"), ROLLOUT_APRON (0),
#     ROLLOUT_KEEP (0.10), ROLLOUT_SEAM (l3_seam_grade_v3.py), ROLLOUT_STOP_AFTER_D, ROLLOUT_EXTRA_D, ROLLOUT_FIELD /
#     ROLLOUT_FR (refit), ROLLOUT_TILES_FROM (refit).
cd "$(dirname "$0")"
RF="../intermediates/rf1"
T="python c1_tracked_run_v2.py --retries 3"
STAGE_C="l3_uplift_field_v21.py"                           # v4: the sheet-geometry adapter (Polnaria)
DRIVER="${ROLLOUT_DRIVER:-l3_mountain_lem_v34.py}"       # v4: v33 (the inverse resample, the handle fix) + the adapter
HH="${ROLLOUT_HH:-margin=150;sloc=30}"                      # R106-1: the integrator's pick (audit F60)
SC="${ROLLOUT_SC:-split=pos;lo=4;rtex=1.0;acc=6}"           # R105: the small-cell case (audit F59)
APRON="${ROLLOUT_APRON:-0}"                                 # R106-2: range fronts measured, not graded (ADQ-137)
KEEP="${ROLLOUT_KEEP:-0.10}"                                # R106-2: the kept-sharp share of each interior join (the author's lower bound; v3's default)
EXTRA_D="${ROLLOUT_EXTRA_D:-}"
ISO="${ROLLOUT_ISO:-fine}"                                  # v3m (R106-5): the isotropic resample axis; Maris runs "coarse" (0.63 km)
SEAM="${ROLLOUT_SEAM:-l3_seam_grade_v4.py}"                # R106-2: the seam producer version that rolls (v1/v2 are the record)
STOP_AFTER_D="${ROLLOUT_STOP_AFTER_D:-}"                   # set to 1: run Stage C [+ fjords] + Stage D only and exit (rerun the chain to continue)
INVENTORY="${ROLLOUT_INVENTORY:-$RF/island_inventory_20260926_v2/inventory.json}"   # v5: R108-4 (the three islands) may name inventory v3
REGIONS="$RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json"
KIND_SET="hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35"
PUB="S12_rollout_v3"
FJORD_SHEETS=" lp kethara kal_torith arisca_ulthwain "
SMALL_CELL_SHEETS=" kal_torith sironia maris "               # cell step < 1 km (R105): the case is active there
slug="$1"; G="$2"; WORK="$3"
[ -n "$slug" ] && [ -n "$G" ] && [ -n "$WORK" ] || { echo "usage: $0 <slug> <generation tag> <fresh work root>"; exit 2; }
case "$slug" in
  ela_tarem)       PART=partition_20260925_v17e_ela_tarem; EXTRA="--ranges $RF/ranges_20260925_v4_ela_tarem --extra $RF/$PART/promotion.json --canyons large,medium --canyon-apron 0.3";;
  kal_ushar)       PART=partition_20260925_v17e_kal_ushar; EXTRA="--ranges $RF/ranges_20260925_v4_kal_ushar --extra $RF/$PART/promotion.json";;
  polnaria)        PART=partition_20260925_v17e_polnaria;  EXTRA="--ranges $RF/ranges_20260925_v4_polnaria --extra $RF/$PART/promotion.json";;
  lp)              PART=partition_20260924_v17d_lp;        EXTRA="";;
  alturasia)       PART=partition_20260924_v17d_alturasia; EXTRA="";;
  arisca_ulthwain) PART=partition_20260924_v17d_arisca_ulthwain; EXTRA="";;
  kal_torith)      PART=partition_20260924_v17d_kal_torith; EXTRA="";;
  karas_guran)     PART=partition_20260924_v17d_karas_guran; EXTRA="";;
  kethara)         PART=partition_20260924_v17d_kethara;   EXTRA="";;
  maris)           PART=partition_20260924_v17d_maris;     EXTRA="";;
  sironia)         PART=partition_20260924_v17b_sironia;   EXTRA="";;
  *) echo "unknown slug $slug"; exit 2;;
esac
step() {
  echo "== START $1 $(date +%H:%M:%S)"
  shift
  "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|giving up|gates|super river|antecedent|flood:|png|soft ceiling|plateau-hill|tiles to run|pass_route|lone_prominence|headroom|peak fit|D28|region kinds|island contract|pass ramp|small-cell|seam|extreme" | tail -14
  echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"
}
SCARG=(); [[ "$SMALL_CELL_SHEETS" == *" $slug "* ]] && SCARG=(--small-cell-case "$SC")
FJ=""; FRARG=""; FJCROP=()
[ "$slug" = "lp" ] && FJCROP=(--crop 560 3380 260 560 --km-px 0.9 --transect "E-W 700|700|3420|700|3900" --transect "E-W 880|880|3500|880|3980" --transect "E-W 1000|1000|3300|1000|3760")
if [[ "$FJORD_SHEETS" == *" $slug "* ]]; then
  FR="$RF/fjord_regions_${G}_$slug"; FRARG="--fjord-regions $FR"
  [ -n "$ROLLOUT_FR" ] && FR="$RF/$ROLLOUT_FR" && FRARG="--fjord-regions $FR"
  [ "$slug" = "lp" ] && [ -d "$RF/fjord_regions_20260926_v2_lp" ] && { FR="$RF/fjord_regions_20260926_v2_lp"; FRARG="--fjord-regions $FR"; }
  EXT=""; [ "$slug" = "lp" ] && EXT="--extend $REGIONS LP-3 --extend-taper-km 150"
  [ "$slug" = "kethara" ] && EXT="--zone $RF/fjord_zone_20260925_v1_kethara/kethara_fjord_zone.npz --centre terrain"
  [ -d "$FR" ] || step "fjord_regions_$slug" $T --authority "R94, R95, R89-2/R90-3, R103-1; R104-5 (the rollout)" --why "fjord regions v3 for the rollout, $slug (LP's parameters; the sheet's D15 fjord-coast districts, or Kethara's confirmed zone)" \
    -- c1_fjord_regions_v3.py --slug $slug --merge-km 800 --close-km 400 --taper-km 150 --wobble-km 90 --axis snap $EXT --out "$FR"
fi
UG="${ROLLOUT_UPSTREAM_TAG:-$G}"                           # v5: the tag of the Stage D / seam / E / F folders (default = this tag)
FLD="$RF/uplift_field_${G}_$slug"; LEM="$RF/mountain_lem_${UG}_$slug"; SG="$RF/seam_grade_${UG}_$slug"; GLA="$RF/glacial_${UG}_$slug"
[ -n "$ROLLOUT_FIELD" ] && FLD="$RF/$ROLLOUT_FIELD"
V17="$RF/heights_v17_${UG}_$slug"; INT="$RF/drainage_integrity_${G}_$slug"; QA="$RF/routing_qa_${G}_$slug"
CC="$RF/sea_cliff_collapse_${G}_$slug"; SCC="$RF/sea_cliff_check_v2_${G}_$slug"   # v5
SPK="$RF/spike_grade_${G}_$slug"   # v6
PL="$RF/plates_v17_${G}_$slug"; SITES="$RF/review_sites_${G}_$slug"; PLR="$RF/plates_review_${G}_$slug"; FRV="$RF/plates_fjord_review_${G}_$slug"; HCC="$RF/hill_cap_check_v4_${G}_$slug"
KS=(); [ -n "$KIND_SET" ] && KS=(--region-kind-set "$KIND_SET")
# refit (R106-3): seed the fresh work folder from the archived tiles once, before the first Stage D attempt
if [ -n "$ROLLOUT_TILES_FROM" ] && [ ! -d "$LEM" ] && [ ! -d "$WORK/$slug" ]; then
  echo "== REFIT: copying the archived tiles from $ROLLOUT_TILES_FROM to $WORK/$slug $(date +%H:%M:%S)"
  mkdir -p "$WORK/$slug" && cp "$ROLLOUT_TILES_FROM"/tile_*.npz "$WORK/$slug"/ && echo "   $(ls "$WORK/$slug" | wc -l) tiles copied"
fi
for pass in 1 2 3; do
  echo "== PASS $pass ($slug, $G)"
  [ -d "$FLD" ] || step "stageC_$slug" $T --authority "R100-2/R102-1 (regions), R100-3/R101-3 (the island contract, ADQ-111 a), R94/R95 (fjords), R99 (ET canyons); R104-5 (the rollout)" --why "Stage C v21 for the rollout, $slug: regions v2 + the 60 km envelope + the island contract (+ fjord regions / canyons where the sheet has them)" \
    -- $STAGE_C --slug $slug --part $RF/$PART --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1 $EXTRA $FRARG \
       --lone-uplands --island-uplands --release-upland-passes --lc-sigma-km 45 --lc-k 3.0 --regions $REGIONS --region-env-sigma-km 60 --island-contract "$INVENTORY" --island-contract-lake-islands --island-contract-keep-fjord --island-contract-plain-share 0.225 --island-contract-region-taper --out "$FLD"
  [ -d "$LEM" ] || step "stageD_$slug" $T --authority "R100-2/R102-1, R102-4..7, R103, R104-1..3, F40 (D27), F44 (D28), F45, F46, F49 (ADQ-132 a), R104-5; R105 (the small-cell case, F59); R106-1 (ADQ-135 a: --hill-headroom, F60); R106-5 (Maris: --iso-mode coarse)" --why "Stage D v34 for the rollout, $slug: the hill headroom on every sheet, the small-cell case where the cells are small, --iso-mode $ISO; fresh tiles or the archived tiles resumed (R106-3)" \
    -- $DRIVER --slug $slug --field "$FLD" --out "$LEM" --work "$WORK/$slug" --iso-mode $ISO \
       --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 14 --upland-steps 300 \
       --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence \
       --upland-u-headroom --upland-peak-fit --pass-ramp --region-kinds "$REGIONS" "${KS[@]}" --hill-headroom "$HH" "${SCARG[@]}" $EXTRA_D --tag "rollout_${slug}_${G}"
  if [ -n "$STOP_AFTER_D" ]; then
    [ -d "$LEM" ] && { echo "== STAGE D DONE ($slug, $G): stopping here as asked (ROLLOUT_STOP_AFTER_D); rerun the chain without it to continue $(date +%H:%M:%S)"; exit 0; }
    continue
  fi
  [ -d "$SG" ] || [ ! -d "$LEM" ] || step "seam_grade_$slug" $T --authority "R106-2 (the seam rule), R106-4 (long water-facing cliffs); ADQ-137 (range fronts measured, not graded)" --why "seam grade ($SEAM) for the rollout, $slug: plateaus and cliffs graded into the land, $KEEP of each interior join kept sharp, range fronts at apron $APRON" \
    -- $SEAM --slug $slug --lem "$LEM" --field "$FLD" --part $RF/$PART --out "$SG" --apron-frac $APRON --keep-share $KEEP --auto-crops 3
  [ -d "$GLA" ] || [ ! -d "$SG" ] || step "stageE_$slug" $T --authority "ADQ-83 (a) (R85); R93-2; R94" --why "Stage E v3 for the rollout, $slug (on the seam-graded surface)" \
    -- l3_glacial_v3.py --slug $slug --field "$FLD" --lem "$SG" --out "$GLA" --fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5
  [ -d "$V17" ] || [ ! -d "$GLA" ] || step "stageF_$slug" $T --authority "R96, R97, R98; the fidelity specification points 5, 11" --why "Stage F v7 for the rollout, $slug" \
    -- l3_plains_stage_v7.py --slug $slug --field "$FLD" --lem "$SG" --glacial "$GLA" --out "$V17" --plains-variety --super-rivers 1 --cliff-island 0.20
  [ -d "$SPK" ] || [ ! -d "$V17" ] || step "spike_grade_$slug" $T --authority "R110-1 (ADQ-159: flatten and grade to neighbours); audit D36" --why "isolated spikes (more than 1,100 m above their whole ring, outside the stamps) graded to their neighbours after Stage F, $slug" \
    -- l3_spike_grade_v1.py --slug $slug --heights "$V17/${slug}_elev_v17.npy" --partition $PART --out "$SPK" --min-excess-m 1100 --max-cells 3
  [ -d "$CC" ] || [ ! -d "$SPK" ] || step "sea_cliff_collapse_$slug" $T --authority "R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: applied as collapse)" --why "the 1,100 m sea-cliff limit applied as collapse after Stage F, $slug: talus 35 deg from the cliff tops; sea coasts, fjord sides, lake shores" \
    -- l3_sea_cliff_collapse_v1.py --slug $slug --heights "$SPK/${slug}_elev_despiked.npy" --partition $PART --field "$FLD" --out "$CC" --limit-m 1100 --talus-deg 35
  [ -d "$INT" ] || [ ! -d "$CC" ] || step "integrity_$slug" $T --authority "the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R104-4" --why "drainage integrity v4 for the rollout, $slug" \
    -- l3_drainage_integrity_v4.py --slug $slug --heights "$CC/${slug}_elev_collapsed.npy" --partition $PART --field "$FLD" --out "$INT"
  [ -d "$QA" ] || [ ! -d "$INT" ] || step "routingQA_$slug" $T --authority "the fidelity specification points 6, 7, 8, 13" --why "routing QA v3 for the rollout, $slug" \
    -- c1_terrain_routing_qa_v3.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --lem "$SG" --field "$FLD" \
       --sinks "$INT/${slug}_integrity_sinks.npy" --basins "$INT/${slug}_integrity_basins.npy" --out "$QA"
  [ -d "$PL" ] || [ ! -d "$INT" ] || step "plates_$slug" $T --authority "R93-R106; the fidelity specification" --why "sheet plates of the rollout's final surface, $slug" \
    -- plates_sheet_build_v4.py --slug $slug --v17 "$V17" --lem "$SG" --glacial "$GLA" --field "$FLD" --heights "$INT/${slug}_elev_integrity.npy" --pub-dir $PUB --out "$PL"
  [ -d "$SITES" ] || [ ! -d "$INT" ] || step "review_sites_$slug" $T --authority "the fidelity specification point 13" --why "review sites chosen from the rollout build, $slug" \
    -- c1_review_sites_v1.py --slug $slug --field "$FLD" --v17 "$V17" --integrity "$INT" --partition $PART --out "$SITES"
  if [ -d "$SITES" ] && [ ! -d "$PLR" ]; then
    CROPS=()
    while IFS= read -r line; do line="${line%$'\r'}"; [ -n "$line" ] && CROPS+=(--crop "$line"); done < "$SITES/crops.txt"
    step "plates_review_$slug" $T --authority "the fidelity specification point 13" --why "review crops of the rollout's final surface beside their references, $slug" \
      -- plates_review_v2.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --out "$PLR" \
         --title "$slug heights v17 ROLLOUT ${G} (final surface; the R106 pipeline: v32 hill headroom + seam grade; iso $ISO): review sites chosen from the build" "${CROPS[@]}"
  fi
  if [ -n "$FRARG" ]; then
    [ -d "$FRV" ] || [ ! -d "$INT" ] || step "plates_fjord_review_$slug" $T --authority "R94, R95; the fidelity specification point 10" --why "R94 fjord review of the rollout build, $slug" \
      -- plates_fjord_review_v1.py --slug $slug --origin 0 0 --field "$FLD" --regions "$FR" --start "$SG/${slug}_lem_start.npy" --lem "$SG/${slug}_lem.npy" --glacial "$GLA/${slug}_glacial.npy" --final "$INT/${slug}_elev_integrity.npy" --partition $PART --out "$FRV" "${FJCROP[@]}" \
         --title "$slug heights v17 ROLLOUT ${G}: the R94 fjord upland, seam grade, Stage E troughs, F v6, integrity v3"
  fi
  [ -d "$HCC" ] || [ ! -d "$INT" ] || step "hill_cap_check_v4_$slug" $T --authority "audit D27 / F40, D28 / F44" --why "the D27/D28 measure (v4) on the rollout build, $slug" \
    -- _s12_patchers/scratch_2026-09-26/hill_cap_check_v4.py --slug $slug --field "$FLD" --partition $PART --lem "$SG" --integrity "$INT" --out "$HCC"
  [ -d "$SCC" ] || [ ! -d "$INT" ] || step "sea_cliff_check_$slug" $T --authority "R107-7; R108-1" --why "the 1,100 m sea-cliff gate on the final surface, $slug" \
    -- c1_sea_cliff_check_v2.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --out "$SCC"
  [ -d "$PLR" ] && [ -d "$HCC" ] && [ -d "$SCC" ] && break
done
if [ -d "$PLR" ] && [ -d "$HCC" ] && [ -d "$SCC" ]; then echo "== ROLLOUT $slug $G DONE $(date +%H:%M:%S)"; else echo "== ROLLOUT $slug $G NOT DONE after 3 passes $(date +%H:%M:%S)"; exit 4; fi
