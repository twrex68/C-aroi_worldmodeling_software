#!/usr/bin/env bash
# S12 chain G4 (R88 / ADQ-89 go): the corrected Stage D sweep -- D {0.2, 2} x acc_crit {0,10,40} on lp_alpine, lp_fjord,
# et_alpine, + D 2 on lp_himalayan (D 0.2 there exists). D 20 omitted: 36 s/step measured (1-3 h per run).
cd "$(dirname "$0")"
RF="../intermediates/rf1"
WJ="$RF/lem_sweep_windows_20260924_v2.json"
run() {  # window D DN A
  read slug y0 x0 <<< $(python -c "import json;d=json.load(open('$WJ'))['$1'];print(d['slug'],d['window'][0],d['window'][1])")
  echo "== START $1 D$2 A$4"
  python c1_tracked_run_v2.py --retries 2 --authority "R88 (ADQ-89: corrected Stage D sweep)" \
    --why "Stage D sweep (corrected D range): $1, D $2 m2/yr, acc_crit $4 km2 (K_alp 1.25e-3, U0 6e-4, dt 1e5)" \
    -- l3_mountain_lem_v2.py --slug $slug --field "$RF/uplift_field_20260924_v1_$slug" --window $y0 $x0 1024 1024 \
       --kalp 1.25e-3 --u0 6e-4 --D $2 --acc-crit $4 --dt 1e5 --max-steps 300 --tag "$1_D$2_A$4" \
       --out "$RF/lem_sweep_20260924_$1_D$3_A$4" 2>&1 | grep -E "Traceback|Error|REFUSED" | tail -3
  echo "== END $1 D$2 A$4 exit ${PIPESTATUS[0]}"
}
for w in lp_alpine lp_fjord et_alpine; do for A in 0 10 40; do run $w 0.2 2em1 $A; done; done
for w in lp_himalayan lp_alpine lp_fjord et_alpine; do for A in 0 10 40; do run $w 2 2ep0 $A; done; done
python plates_lem_sweep_v3.py --windows "$WJ" --tag v3 --ds 0.2 2 2>&1 | tail -30
echo "== CHAIN G4 DONE"
