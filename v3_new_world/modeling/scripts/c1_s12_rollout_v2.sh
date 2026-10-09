#!/usr/bin/env bash
# S12 ROLLOUT chain v2 (2026-09-27 22:40): v1 + the driver and extra Stage D flags from the environment (ROLLOUT_DRIVER, ROLLOUT_EXTRA_D)
#   for the Kethara fjord refit (R104-8); with neither set it is v1 line for line. v1 stays as the record of the ET/LP/Kethara runs.
# S12 ROLLOUT chain (R104-5, 2026-09-27: "after this round roll to all plates, no more tuning or corrections").
#   One sheet per invocation, every producer through the tracked runner, one at a time:
#     Stage C  l3_uplift_field_v20  (v17 + v18 --island-contract [lake islands, keep fjord] + v19 regions win on island cells + v20 plain-share 0.225 (R104-7); the regions file v2; the fjord regions where the sheet has them)
#     fjord    c1_fjord_regions_v3  (LP's parameters; only the sheets listed in FJORD_SHEETS; LP adds --extend LP-3)
#     Stage D  l3_mountain_lem_v27  (v24 + v25 --region-kinds + v26 lones on the type clock + v27 the island peak fit; the D27/pass/lone/D28/ramp flags; fresh tiles)
#     Stage E  l3_glacial_v2 -> Stage F l3_plains_stage_v6 -> l3_drainage_integrity_v3 -> c1_terrain_routing_qa_v2
#     plates_sheet_build_v3 (pub-dir S12_rollout_v1) -> c1_review_sites_v1 -> plates_review_v1 -> [plates_fjord_review_v1] -> hill_cap_check_v3
#   usage: bash c1_s12_rollout_v1.sh <slug> <generation tag, e.g. 20260927_v1> <fresh work root>
#   The driver/Stage C names and the calibration pick (KIND_SET) are set ONCE below when the round's producers land;
#   nothing is tuned per sheet. A sheet whose Stage D gates are not all green is still finished to the plates and its
#   report says so (R104-5: recorded, not fixed).
cd "$(dirname "$0")"
RF="../intermediates/rf1"
T="python c1_tracked_run_v2.py --retries 3"
STAGE_C="l3_uplift_field_v20.py"            # the round's Stage C (v18 island contract + v19 regions win on island cells + v20 the 22.5% plain-kept islands, R104-7)
DRIVER="${ROLLOUT_DRIVER:-l3_mountain_lem_v27.py}"   # v2 of the chain: the driver and extra Stage D flags can come from the environment (the Kethara fjord refit, R104-8: ROLLOUT_DRIVER=l3_mountain_lem_v29.py ROLLOUT_EXTRA_D="--fjord-detail --fjord-detail-set rel=24:0;kvar=0;peakfit=1;t=50")
EXTRA_D="${ROLLOUT_EXTRA_D:-}"
INVENTORY="$RF/island_inventory_20260926_v2/inventory.json"
REGIONS="$RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json"
KIND_SET="hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35"   # R104-3: agent_E's recommendation (F51) -- replaced by the author's pick if one comes; plateau kinds keep 0.75/25
PUB="S12_rollout_v1"
FJORD_SHEETS=" lp kethara kal_torith arisca_ulthwain "   # R95: the sheets whose district loader marks D15 fjord coast (checked 2026-09-27; Sironia/Maris have no confirmed extent)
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
  "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|giving up|gates|super river|antecedent|flood:|png|soft ceiling|plateau-hill|tiles to run|pass_route|lone_prominence|headroom|peak fit|D28|region kinds|island contract|pass ramp" | tail -12
  echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"
}
FJ=""; FRARG=""; FJCROP=()
[ "$slug" = "lp" ] && FJCROP=(--crop 560 3380 260 560 --km-px 0.9 --transect "E-W 700|700|3420|700|3900" --transect "E-W 880|880|3500|880|3980" --transect "E-W 1000|1000|3300|1000|3760")
if [[ "$FJORD_SHEETS" == *" $slug "* ]]; then
  FR="$RF/fjord_regions_${G}_$slug"; FRARG="--fjord-regions $FR"
  [ -n "$ROLLOUT_FR" ] && FR="$RF/$ROLLOUT_FR" && FRARG="--fjord-regions $FR"     # v2: a refit reuses the existing fjord regions (the step below is then skipped)
  # LP's fjord regions already exist as a tracked generation (R103-1, bit-exact on rerun): reuse them, no duplicate
  [ "$slug" = "lp" ] && [ -d "$RF/fjord_regions_20260926_v2_lp" ] && { FR="$RF/fjord_regions_20260926_v2_lp"; FRARG="--fjord-regions $FR"; }
  EXT=""; [ "$slug" = "lp" ] && EXT="--extend $REGIONS LP-3 --extend-taper-km 150"
  # Kethara: the confirmed R90-3 zone (land within 200 km of the indented northern sea) with the terrain-weighted centre (R89-2),
  # not its 6.3 M km2 of D15 district blocks; Kal Torith and Arisca-Ulthwain: their D15 blocks (dry-run 2026-09-27: 853,000 km2 N-S;
  # three southern regions of 127,000-254,000 km2); Sironia and Maris: no D15 blocks and no confirmed extent -> no fjord upland.
  [ "$slug" = "kethara" ] && EXT="--zone $RF/fjord_zone_20260925_v1_kethara/kethara_fjord_zone.npz --centre terrain"
  [ -d "$FR" ] || step "fjord_regions_$slug" $T --authority "R94, R95 (every fjord-indicated coast), R89-2/R90-3 (Kethara's zone), R103-1 (LP-3); R104-5 (the rollout)" --why "fjord regions v3 for the rollout, $slug (LP's parameters; the sheet's D15 fjord-coast districts, or Kethara's confirmed zone)" \
    -- c1_fjord_regions_v3.py --slug $slug --merge-km 800 --close-km 400 --taper-km 150 --wobble-km 90 --axis snap $EXT --out "$FR"
fi
FLD="$RF/uplift_field_${G}_$slug"; LEM="$RF/mountain_lem_${G}_$slug"; GLA="$RF/glacial_${G}_$slug"
# v2: a refit reuses an existing field / fjord regions (their steps are then skipped by the folder guards; no duplicate generation)
[ -n "$ROLLOUT_FIELD" ] && FLD="$RF/$ROLLOUT_FIELD"
V17="$RF/heights_v17_${G}_$slug"; INT="$RF/drainage_integrity_${G}_$slug"; QA="$RF/routing_qa_${G}_$slug"
PL="$RF/plates_v17_${G}_$slug"; SITES="$RF/review_sites_${G}_$slug"; PLR="$RF/plates_review_${G}_$slug"; FRV="$RF/plates_fjord_review_${G}_$slug"; HCC="$RF/hill_cap_check_v3_${G}_$slug"
KS=(); [ -n "$KIND_SET" ] && KS=(--region-kind-set "$KIND_SET")     # kind names carry spaces: an array, quoted below
for pass in 1 2 3; do
  echo "== PASS $pass ($slug, $G)"
  [ -d "$FLD" ] || step "stageC_$slug" $T --authority "R100-2/R102-1 (regions), R100-3/R101-3 (the island contract, ADQ-111 a), R94/R95 (fjords), R99 (ET canyons); R104-5 (the rollout)" --why "Stage C v18 for the rollout, $slug: regions v2 + the 60 km envelope + the island contract (+ fjord regions / canyons where the sheet has them)" \
    -- $STAGE_C --slug $slug --part $RF/$PART --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1 $EXTRA $FRARG \
       --lone-uplands --island-uplands --release-upland-passes --lc-sigma-km 45 --lc-k 3.0 --regions $REGIONS --region-env-sigma-km 60 --island-contract "$INVENTORY" --island-contract-lake-islands --island-contract-keep-fjord --island-contract-plain-share 0.225 --island-contract-region-taper --out "$FLD"
  [ -d "$LEM" ] || step "stageD_$slug" $T --authority "R100-2/R102-1, R102-4..7, R103, R104-1..3 (specks, peak, per-kind dissection), F40 (D27), F44 (D28), F45, F46, F49 (the ramp, ADQ-132 a); R104-5 (the rollout)" --why "Stage D v25 for the rollout, $slug: the final driver, fresh tiles" \
    -- $DRIVER --slug $slug --field "$FLD" --out "$LEM" --work "$WORK/$slug" --iso-mode fine \
       --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 14 --upland-steps 300 \
       --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence \
       --upland-u-headroom --upland-peak-fit --pass-ramp --region-kinds "$REGIONS" "${KS[@]}" $EXTRA_D --tag "rollout_${slug}_${G}"
  [ -d "$GLA" ] || step "stageE_$slug" $T --authority "ADQ-83 (a) (R85); R93-2; R94" --why "Stage E v2 for the rollout, $slug" \
    -- l3_glacial_v2.py --slug $slug --field "$FLD" --lem "$LEM" --out "$GLA" --fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5
  [ -d "$V17" ] || step "stageF_$slug" $T --authority "R96, R97, R98; the fidelity specification points 5, 11" --why "Stage F v6 for the rollout, $slug" \
    -- l3_plains_stage_v6.py --slug $slug --field "$FLD" --lem "$LEM" --glacial "$GLA" --out "$V17" --plains-variety --super-rivers 1 --cliff-island 0.20
  [ -d "$INT" ] || step "integrity_$slug" $T --authority "the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R104-4" --why "drainage integrity v3 for the rollout, $slug" \
    -- l3_drainage_integrity_v3.py --slug $slug --heights "$V17/${slug}_elev_v17.npy" --partition $PART --field "$FLD" --out "$INT"
  [ -d "$QA" ] || step "routingQA_$slug" $T --authority "the fidelity specification points 6, 7, 8, 13" --why "routing QA v2 for the rollout, $slug" \
    -- c1_terrain_routing_qa_v2.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --lem "$LEM" --field "$FLD" \
       --sinks "$INT/${slug}_integrity_sinks.npy" --basins "$INT/${slug}_integrity_basins.npy" --out "$QA"
  [ -d "$PL" ] || step "plates_$slug" $T --authority "R93-R104; the fidelity specification" --why "sheet plates of the rollout's final surface, $slug" \
    -- plates_sheet_build_v3.py --slug $slug --v17 "$V17" --lem "$LEM" --glacial "$GLA" --field "$FLD" --heights "$INT/${slug}_elev_integrity.npy" --pub-dir $PUB --out "$PL"
  [ -d "$SITES" ] || step "review_sites_$slug" $T --authority "the fidelity specification point 13" --why "review sites chosen from the rollout build, $slug" \
    -- c1_review_sites_v1.py --slug $slug --field "$FLD" --v17 "$V17" --integrity "$INT" --partition $PART --out "$SITES"
  if [ -d "$SITES" ] && [ ! -d "$PLR" ]; then
    CROPS=()
    while IFS= read -r line; do line="${line%$'\r'}"; [ -n "$line" ] && CROPS+=(--crop "$line"); done < "$SITES/crops.txt"
    step "plates_review_$slug" $T --authority "the fidelity specification point 13" --why "review crops of the rollout's final surface beside their references, $slug" \
      -- plates_review_v1.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --out "$PLR" \
         --title "$slug heights v17 ROLLOUT ${G} (final surface; the R104-5 pipeline): review sites chosen from the build" "${CROPS[@]}"
  fi
  if [ -n "$FRARG" ]; then
    [ -d "$FRV" ] || [ ! -d "$INT" ] || step "plates_fjord_review_$slug" $T --authority "R94, R95; the fidelity specification point 10" --why "R94 fjord review of the rollout build, $slug" \
      -- plates_fjord_review_v1.py --slug $slug --origin 0 0 --field "$FLD" --regions "$FR" --start "$LEM/${slug}_lem_start.npy" --lem "$LEM/${slug}_lem.npy" --glacial "$GLA/${slug}_glacial.npy" --final "$INT/${slug}_elev_integrity.npy" --partition $PART --out "$FRV" "${FJCROP[@]}" \
         --title "$slug heights v17 ROLLOUT ${G}: the R94 fjord upland, Stage E troughs, F v6, integrity v3"
  fi
  [ -d "$HCC" ] || [ ! -d "$INT" ] || step "hill_cap_check_v3_$slug" $T --authority "audit D27 / F40, D28 / F44" --why "the D27/D28 measure (v3) on the rollout build, $slug" \
    -- _s12_patchers/scratch_2026-09-26/hill_cap_check_v3.py --slug $slug --field "$FLD" --partition $PART --lem "$LEM" --integrity "$INT" --out "$HCC"
  [ -d "$PLR" ] && [ -d "$HCC" ] && break
done
echo "== ROLLOUT $slug $G DONE $(date +%H:%M:%S)"
