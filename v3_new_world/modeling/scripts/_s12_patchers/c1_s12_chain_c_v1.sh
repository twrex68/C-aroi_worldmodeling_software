#!/usr/bin/env bash
# S12 chain C (R86-1): Stage G rollout at 2x -> partition v17 on all eleven sheets, sequential tracked runs.
cd "$(dirname "$0")"
RF="../intermediates/rf1"
for s in lp ela_tarem alturasia arisca_ulthwain kal_torith kal_ushar karas_guran kethara maris polnaria sironia; do
  echo "== START $s"
  python c1_tracked_run_v2.py --retries 2 --authority "R86-1 (ADQ-84: 2x)" \
    --why "Stage G rollout: partition v17 for $s (shoreline feather v3 at 2x; sea coasts and lake shores)" \
    -- l3_shoreline_feather_v3.py --slug $s --mult 2.0 --out "$RF/partition_20260924_v17_$s" 2>&1 | grep -E "GATES|Traceback|Error|REFUSED" | tail -3
  echo "== END $s exit ${PIPESTATUS[0]}"
done
echo "== CHAIN C DONE"
