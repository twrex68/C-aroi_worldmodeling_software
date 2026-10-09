#!/usr/bin/env bash
# S12 chain J (R90-3/5): after chain I -- delineations as tracked generations, the promotions (partition v17e + ranges v4
# for ET, PO, KU), the Kethara fjord zone, Stage C v3 on ET, then the ET window of the ADQ-96 sweep.
cd "$(dirname "$0")"
RF="../intermediates/rf1"
until grep -q "CHAIN I DONE" "$TEMP/chain_i.log"; do sleep 30; done
T="python c1_tracked_run_v2.py --retries 2"
KU_IMG="../../../Review/overlays and ai output/S12_range_atlas/KU additional Mountains circled.png"
$T --authority "R90-3" --why "lone-cluster candidates (gap 0.35, the confirmed plate) for ET + Polnaria" -- c1_lone_cluster_candidates_v2.py --slugs ela_tarem polnaria --out "$RF/lone_clusters_20260925_v2" 2>&1 | tail -1
$T --authority "R90-5" --why "the author's red circles on Kal Ushar -> candidate range clusters (R7 60% rule)" -- c1_author_circles_extract_v1.py --slug kal_ushar --image "$KU_IMG" --header-px 64 --scale 6 --out "$RF/author_circles_20260925_v1_kal_ushar" 2>&1 | tail -4
$T --authority "R90-3" --why "promote the confirmed ET ranges: crescent (Andean, seaward) R06, square (dissected) R07" -- l3_range_promote_v1.py --slug ela_tarem --part "$RF/partition_20260924_v17d_ela_tarem" --clusters "$RF/lone_clusters_20260925_v2" --promote C01:6:cordillera:seaward C02:7:dissected:none --out-part "$RF/partition_20260925_v17e_ela_tarem" --out-ranges "$RF/ranges_20260925_v4_ela_tarem" 2>&1 | tail -3
$T --authority "R90-3" --why "promote the confirmed Polnaria interior range (alpine, glaciated) R04" -- l3_range_promote_v1.py --slug polnaria --part "$RF/partition_20260924_v17b_polnaria" --clusters "$RF/lone_clusters_20260925_v2" --promote C01:4:old_glaciated:none --out-part "$RF/partition_20260925_v17e_polnaria" --out-ranges "$RF/ranges_20260925_v4_polnaria" 2>&1 | tail -2
$T --authority "R90-5" --why "promote the author-circled Kal Ushar ranges (all alpine) R05-R08" -- l3_range_promote_v1.py --slug kal_ushar --part "$RF/partition_20260924_v17d_kal_ushar" --clusters "$RF/author_circles_20260925_v1_kal_ushar" --promote C01:5:alpine:none C02:6:alpine:none C03:7:alpine:none C04:8:alpine:none --out-part "$RF/partition_20260925_v17e_kal_ushar" --out-ranges "$RF/ranges_20260925_v4_kal_ushar" 2>&1 | tail -5
$T --authority "R89-2, R90-3" --why "Kethara northern fjord coast zone + intensity (as confirmed)" -- c1_fjord_zone_v1.py --slug kethara --out "$RF/fjord_zone_20260925_v1_kethara" 2>&1 | tail -1
echo "== PROMOTIONS DONE"
$T --authority "R90-1, R90-3" --why "Stage C v3 on Ela Tarem (partition v17e with the promoted crescent + square)" -- l3_uplift_field_v3.py --slug ela_tarem --part "$RF/partition_20260925_v17e_ela_tarem" --ruled "$RF/range_types_ruled_20260925_v4" --atlas "$RF/range_atlas_20260924_v1" --ranges "$RF/ranges_20260925_v4_ela_tarem" --extra "$RF/partition_20260925_v17e_ela_tarem/promotion.json" --out "$RF/uplift_field_20260925_v3_ela_tarem" 2>&1 | tail -2
echo "== END stageC ela_tarem"
WJ="$RF/lem_sweep_windows_20260924_v2.json"
read slug y0 x0 <<< $(python -c "import json;d=json.load(open('$WJ'))['et_alpine'];print(d['slug'],d['window'][0],d['window'][1])")
for D in 0.3 0.6 1.0; do
  DN=$(python -c "print(str($D).replace('.','p'))")
  echo "== START et_alpine D$D"
  $T --authority "R90-2 (ADQ-96)" --why "Stage D sweep 2: et_alpine, alpine D $D, per-type carving (acc scale 1, lones 0), max 600" \
    -- l3_mountain_lem_v4.py --slug $slug --field "$RF/uplift_field_20260925_v3_$slug" --window $y0 $x0 1024 1024 \
       --kalp 1.25e-3 --u0 6e-4 --D $D --acc-scale 1.0 --dt 1e5 --max-steps 600 --tag "et_alpine_D${D}" \
       --out "$RF/lem_sweep2_20260925_et_alpine_D${DN}" 2>&1 | grep -E "Traceback|Error|REFUSED" | tail -3
  echo "== END et_alpine D$D exit ${PIPESTATUS[0]}"
done
echo "== CHAIN J DONE"
