#!/usr/bin/env bash
# S12 chain K (R90-2 follow-through): Stage C v5 (calibrated diffusion) on LP + ET, then one confirmation run per
# window with driver v5 (rescale clip [0.2, 5]) at the alpine base D 0.3; then scoring (v6).
cd "$(dirname "$0")"
RF="../intermediates/rf1"
T="python c1_tracked_run_v2.py --retries 2"
$T --authority "R90-2" --why "Stage C v5 (calibrated per-type diffusion) on LP" -- l3_uplift_field_v5.py --slug lp --part "$RF/partition_20260924_v17d_lp" --ruled "$RF/range_types_ruled_20260925_v4" --atlas "$RF/range_atlas_20260924_v1" --out "$RF/uplift_field_20260925_v5_lp" 2>&1 | tail -1
$T --authority "R90-2, R90-3" --why "Stage C v5 (calibrated per-type diffusion) on Ela Tarem (v17e)" -- l3_uplift_field_v5.py --slug ela_tarem --part "$RF/partition_20260925_v17e_ela_tarem" --ruled "$RF/range_types_ruled_20260925_v4" --atlas "$RF/range_atlas_20260924_v1" --ranges "$RF/ranges_20260925_v4_ela_tarem" --extra "$RF/partition_20260925_v17e_ela_tarem/promotion.json" --out "$RF/uplift_field_20260925_v5_ela_tarem" 2>&1 | tail -1
echo "== END stageC v5"
WJ="$RF/lem_sweep_windows_20260924_v2.json"
for w in lp_himalayan lp_alpine et_alpine; do
  read slug y0 x0 <<< $(python -c "import json;d=json.load(open('$WJ'))['$w'];print(d['slug'],d['window'][0],d['window'][1])")
  echo "== START confirm $w"
  $T --authority "R90-2 (ADQ-96 calibration confirmation)" --why "confirmation: $w with the calibrated table (alpine D 0.3; himalayan x2.7; Andean x2.3), driver v5" \
    -- l3_mountain_lem_v5.py --slug $slug --field "$RF/uplift_field_20260925_v5_$slug" --window $y0 $x0 1024 1024 \
       --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --tag "confirm_${w}" \
       --out "$RF/lem_confirm_20260925_${w}_D0p3" 2>&1 | grep -E "Traceback|Error|REFUSED" | tail -3
  echo "== END confirm $w exit ${PIPESTATUS[0]}"
done
echo "== CHAIN K DONE"
