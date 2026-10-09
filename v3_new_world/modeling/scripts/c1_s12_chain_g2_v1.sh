#!/usr/bin/env bash
# S12 chain G2 (R87-2; after F2): the Stage D calibration sweep -- 4 windows x D {2e-3,2e-2,2e-1} x acc_crit {0,10,40}, tracked, one at a time.
cd "$(dirname "$0")"
RF="../intermediates/rf1"
until grep -q "CHAIN F2 DONE" "$TEMP/chain_f2.log"; do sleep 15; done
WJ="$RF/lem_sweep_windows_20260924_v1.json"
python c1_tracked_run_v2.py --authority "R87-2" --why "Stage D sweep windows (most family range px per 1024^2 window)" \
  -- c1_lem_sweep_windows_v1.py --out "$WJ" 2>&1 | tail -6
for w in lp_himalayan lp_alpine lp_fjord et_alpine; do
  read slug y0 x0 <<< $(python -c "import json;d=json.load(open('$WJ'))['$w'];print(d['slug'],d['window'][0],d['window'][1])")
  for D in 2e-3 2e-2 2e-1; do
    DN=$(python -c "print(f'{float(\"$D\"):.0e}'.replace('e-0','em').replace('e+0','ep'))")
    for A in 0 10 40; do
      echo "== START $w D$D A$A"
      python c1_tracked_run_v2.py --retries 2 --authority "R87-2 (ADQ-87: the Stage D sweep)" \
        --why "Stage D sweep: $w, D $D m2/yr, acc_crit $A km2 (K_alp 1.25e-3, U0 6e-4, dt 1e5)" \
        -- l3_mountain_lem_v1.py --slug $slug --field "$RF/uplift_field_20260924_v1_$slug" --window $y0 $x0 1024 1024 \
           --kalp 1.25e-3 --u0 6e-4 --D $D --acc-crit $A --dt 1e5 --max-steps 300 --tag "${w}_D${D}_A${A}" \
           --out "$RF/lem_sweep_20260924_${w}_D${DN}_A${A}" 2>&1 | grep -E "Traceback|Error|REFUSED" | tail -3
      echo "== END $w D$D A$A exit ${PIPESTATUS[0]}"
    done
  done
done
python plates_lem_sweep_v1.py --windows "$WJ" --tag v1 2>&1 | tail -45
echo "== CHAIN G2 DONE"
