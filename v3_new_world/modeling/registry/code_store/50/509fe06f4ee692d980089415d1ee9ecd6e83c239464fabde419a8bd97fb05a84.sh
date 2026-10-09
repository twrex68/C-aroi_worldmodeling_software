#!/usr/bin/env bash
# S12 chain B (R85-3): Stage G v3 candidates on LP (taper T = max(A_peak, 3 px)), sequential tracked runs.
cd "$(dirname "$0")"
RF="../intermediates/rf1"
for m in 050 100 200 400; do
  mult=$(python -c "print(int('$m')/100)")
  echo "== START feather v3 a$m"
  python c1_tracked_run_v2.py --retries 2 --authority "R85-3 (R84-3/R84-4)" \
    --why "Stage G v3 candidate ${mult}x on LP (self-similar, taper max(A_peak, 3 px)) after the v2 plate showed the taper suppressing 2x/4x" \
    -- l3_shoreline_feather_v3.py --slug lp --mult $mult --out "$RF/shore_feather_20260924_lp_v3_a$m" 2>&1 | grep -E "GATES|Traceback|Error|REFUSED" | tail -3
  echo "== END exit ${PIPESTATUS[0]}"
done
echo "== CHAIN B DONE"
