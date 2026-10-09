#!/usr/bin/env bash
# S12 chain G5 (R88): resume the corrected Stage D sweep after the session break (chain G4 died during lp_fjord D2 A40,
# before it wrote anything): the 4 remaining runs, the scorer (v3), then the tracked range atlas + type proposal (chain H).
cd "$(dirname "$0")"
RF="../intermediates/rf1"
WJ="$RF/lem_sweep_windows_20260924_v2.json"
run() {
  read slug y0 x0 <<< $(python -c "import json;d=json.load(open('$WJ'))['$1'];print(d['slug'],d['window'][0],d['window'][1])")
  echo "== START $1 D$2 A$4"
  python c1_tracked_run_v2.py --retries 2 --authority "R88 (ADQ-89: corrected Stage D sweep)" \
    --why "Stage D sweep (corrected D range, resumed): $1, D $2 m2/yr, acc_crit $4 km2 (K_alp 1.25e-3, U0 6e-4, dt 1e5)" \
    -- l3_mountain_lem_v2.py --slug $slug --field "$RF/uplift_field_20260924_v1_$slug" --window $y0 $x0 1024 1024 \
       --kalp 1.25e-3 --u0 6e-4 --D $2 --acc-crit $4 --dt 1e5 --max-steps 300 --tag "$1_D$2_A$4" \
       --out "$RF/lem_sweep_20260924_$1_D$3_A$4" 2>&1 | grep -E "Traceback|Error|REFUSED" | tail -3
  echo "== END $1 D$2 A$4 exit ${PIPESTATUS[0]}"
}
run lp_fjord 2 2ep0 40
for A in 0 10 40; do run et_alpine 2 2ep0 $A; done
python plates_lem_sweep_v3.py --windows "$WJ" --tag v3 --ds 0.2 2 2>&1 | tail -30
echo "== SWEEP SCORED"
python c1_tracked_run_v2.py --authority "R88-2" --why "numbered range atlas (evidence per author-circled range) for the mountain-type recheck" \
  -- c1_range_atlas_v1.py --out "$RF/range_atlas_20260924_v1" 2>&1 | tail -2
python c1_tracked_run_v2.py --authority "R88-2" --why "integrator's proposed mountain type + front side per range (ADQ-91, ruled with corrections in R89)" \
  -- c1_range_type_proposal_v1.py --atlas "$RF/range_atlas_20260924_v1" --out "$RF/range_type_proposal_20260924_v1" 2>&1 | tail -2
echo "== CHAIN G5 DONE"
