#!/usr/bin/env bash
# S12 chain I (R90-1/2): Stage C v2 on LP (ruled types v4), then the ADQ-96 sweep on the two LP windows:
# alpine D {0.3, 0.6, 1.0} x the per-type table (acc scale 1; lones 0), max 600 steps. (ET window after its promotion.)
cd "$(dirname "$0")"
RF="../intermediates/rf1"
WJ="$RF/lem_sweep_windows_20260924_v2.json"
python c1_tracked_run_v2.py --authority "R90-1, R89" --why "Stage C v2 on LP: ruled families + fronts; carving by type with per-range seeds/directions" \
  -- l3_uplift_field_v2.py --slug lp --part "$RF/partition_20260924_v17d_lp" --ruled "$RF/range_types_ruled_20260925_v4" \
     --atlas "$RF/range_atlas_20260924_v1" --out "$RF/uplift_field_20260925_v2_lp" 2>&1 | tail -2
echo "== END stageC lp"
for w in lp_himalayan lp_alpine; do
  read slug y0 x0 <<< $(python -c "import json;d=json.load(open('$WJ'))['$w'];print(d['slug'],d['window'][0],d['window'][1])")
  for D in 0.3 0.6 1.0; do
    DN=$(python -c "print(str($D).replace('.','p'))")
    echo "== START $w D$D"
    python c1_tracked_run_v2.py --retries 2 --authority "R90-2 (ADQ-96: Stage D follow-up sweep)" \
      --why "Stage D sweep 2: $w, alpine D $D m2/yr, per-type carving table (acc scale 1, lones 0), max 600 steps" \
      -- l3_mountain_lem_v4.py --slug $slug --field "$RF/uplift_field_20260925_v2_$slug" --window $y0 $x0 1024 1024 \
         --kalp 1.25e-3 --u0 6e-4 --D $D --acc-scale 1.0 --dt 1e5 --max-steps 600 --tag "${w}_D${D}" \
         --out "$RF/lem_sweep2_20260925_${w}_D${DN}" 2>&1 | grep -E "Traceback|Error|REFUSED" | tail -3
    echo "== END $w D$D exit ${PIPESTATUS[0]}"
  done
done
echo "== CHAIN I DONE"
