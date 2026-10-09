#!/usr/bin/env bash
# S12 chain N2: the REVIEW SET of the chain N candidates (the fidelity specification, point 13), tracked, one at a time.
#   per sheet: review sites chosen from the build (c1_review_sites_v1) -> review crops beside their references
#   (plates_review_v1: native + physical proportions + ETOPO at equal km/px or a labelled poster)
#   LP: the R94 fjord review (profiles by t before/after Stage E, cross-sections vs Norway, the Scandinavia posters).
cd "$(dirname "$0")"
RF="../intermediates/rf1"
T="python c1_tracked_run_v2.py --retries 3"
G=20260926
step() {
  echo "== START $1 $(date +%H:%M:%S)"
  shift
  "$@" 2>&1 | grep -E "Traceback|Error|REFUSED|giving up|png" | tail -4
  echo "== END exit ${PIPESTATUS[0]} $(date +%H:%M:%S)"
}
for pass in 1 2 3; do
  echo "== PASS $pass"
  for slug in ela_tarem lp; do
    if [ $slug = lp ]; then PART=partition_20260924_v17d_lp; else PART=partition_20260925_v17e_ela_tarem; fi
    FLD="$RF/uplift_field_${G}_v1_$slug"; LEM="$RF/mountain_lem_${G}_v1_$slug"; GLA="$RF/glacial_${G}_v1_$slug"
    V17="$RF/heights_v17_${G}_v1_$slug"; INT="$RF/drainage_integrity_${G}_v1_$slug"
    SITES="$RF/review_sites_${G}_v1_$slug"; PLR="$RF/plates_review_${G}_v1_$slug"
    [ -d "$INT" ] || { echo "   $slug: no integrity generation yet"; continue; }
    [ -d "$SITES" ] || step "review_sites_$slug" $T --authority "the fidelity specification point 13" --why "review sites chosen from the build (landform, transition, seeded, worst), $slug" \
      -- c1_review_sites_v1.py --slug $slug --field "$FLD" --v17 "$V17" --integrity "$INT" --partition $PART --out "$SITES"
    if [ -d "$SITES" ] && [ ! -d "$PLR" ]; then
      CROPS=()
      while IFS= read -r line; do [ -n "$line" ] && CROPS+=(--crop "$line"); done < "$SITES/crops.txt"
      step "plates_review_$slug" $T --authority "the fidelity specification point 13" --why "review crops of the final surface beside their references, $slug" \
        -- plates_review_v1.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --out "$PLR" \
           --title "$slug heights v17 candidate ${G}_v1 (final surface after drainage integrity): review sites chosen from the build" "${CROPS[@]}"
    fi
    if [ $slug = lp ]; then
      FRV="$RF/plates_fjord_review_${G}_v1_lp"; FR="$RF/fjord_regions_${G}_v1_lp"
      [ -d "$FRV" ] || step "plates_fjord_review_lp" $T --authority "R94, R95; the fidelity specification point 10" --why "R94 fjord review of the LP candidate: profiles by t before/after Stage E, cross-sections vs Norway" \
        -- plates_fjord_review_v1.py --slug lp --origin 0 0 --field "$FLD" --regions "$FR" --start "$LEM/lp_lem_start.npy" --lem "$LEM/lp_lem.npy" \
           --glacial "$GLA/lp_glacial.npy" --final "$INT/lp_elev_integrity.npy" --partition $PART --out "$FRV" --crop 560 3380 260 560 --km-px 0.9 \
           --transect "E-W 700|700|3420|700|3900" --transect "E-W 880|880|3500|880|3980" --transect "E-W 1000|1000|3300|1000|3760" \
           --title "LP heights v17 candidate ${G}_v1: the R94 fjord upland (transient T 35 Myr, fine), Stage E fjord troughs, F v4, integrity v2"
    fi
  done
  done_all=1
  for slug in ela_tarem lp; do [ -d "$RF/plates_review_${G}_v1_$slug" ] || done_all=0; done
  [ -d "$RF/plates_fjord_review_${G}_v1_lp" ] || done_all=0
  [ $done_all = 1 ] && break
done
echo "== CHAIN N2 DONE $(date +%H:%M:%S)"
