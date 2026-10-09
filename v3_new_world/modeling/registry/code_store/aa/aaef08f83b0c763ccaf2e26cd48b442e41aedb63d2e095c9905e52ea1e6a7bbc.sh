#!/bin/bash
# Walk the ten continents through b2_rollout_v5.sh, smallest frame first, inside a wall-clock budget.
# Call repeatedly until it prints ALL DONE. usage: b2_all_v5.sh [BUDGET]
BUDGET=${1:-150}
for SL in arisca_ulthwain kal_ushar ela_tarem karas_guran kal_torith kethara alturasia maris sironia lp; do
  [ -f intermediates/rf1/b1/.v5_$SL.f ] && continue
  bash scripts/b2_rollout_v5.sh $SL $BUDGET || { echo "!! $SL FAILED"; exit 1; }
  [ $SECONDS -ge $BUDGET ] && { echo "-- budget reached at $SL (${SECONDS}s)"; exit 0; }
done
n=$(ls intermediates/rf1/b1/.v5_*.f 2>/dev/null | wc -l); echo "ALL DONE ($n/10)"
