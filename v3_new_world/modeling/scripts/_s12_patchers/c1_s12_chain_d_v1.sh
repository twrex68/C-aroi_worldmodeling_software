#!/usr/bin/env bash
# S12 chain D (R86-2): lake lobe pass candidates on LP (on partition v17), sequential tracked runs; then the plate.
cd "$(dirname "$0")"
RF="../intermediates/rf1"
until grep -q "CHAIN C DONE" "$TEMP/chain_c.log"; do sleep 10; done
for f in 04 08 12; do
  echo "== START lobe f$f"
  python c1_tracked_run_v2.py --retries 2 --authority "R86-2 (ADQ-85)" \
    --why "lake lobe pass candidate frac 0.$f on LP (lakes only, on partition v17; plates first)" \
    -- l3_lake_lobe_v1.py --slug lp --base "$RF/partition_20260924_v17_lp" --frac 0.$f --out "$RF/lake_lobe_20260924_lp_f$f" 2>&1 | grep -E "GATES|Traceback|Error|REFUSED|lake " | tail -8
  echo "== END lobe f$f exit ${PIPESTATUS[0]}"
done
python plates_lake_lobe_decision_v1.py --slug lp --base "$RF/partition_20260924_v17_lp" --tag v1 \
  --gens "$RF/lake_lobe_20260924_lp_f04" "$RF/lake_lobe_20260924_lp_f08" "$RF/lake_lobe_20260924_lp_f12" 2>&1 | tail -2
echo "== CHAIN D DONE"
