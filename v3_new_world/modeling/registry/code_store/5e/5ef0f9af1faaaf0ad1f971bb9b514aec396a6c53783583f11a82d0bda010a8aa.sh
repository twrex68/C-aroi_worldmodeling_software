#!/usr/bin/env bash
# S12 chain E (R86-1): partition v17 with producer v4 (perched-lake hold) -> partition_20260924_v17b_<slug>, all eleven
# sheets, sequential tracked runs; then the lake lobe candidates on v17b LP and their decision plate (R86-2).
cd "$(dirname "$0")"
RF="../intermediates/rf1"
for s in karas_guran lp ela_tarem alturasia arisca_ulthwain kal_torith kal_ushar kethara maris polnaria sironia; do
  echo "== START $s"
  python c1_tracked_run_v2.py --retries 2 --authority "R86-1 (ADQ-84: 2x)" \
    --why "partition v17b for $s: shoreline feather producer v4 at 2x (v3 + perched-lake hold after the Karas Guran ring-seal failure)" \
    -- l3_shoreline_feather_v4.py --slug $s --mult 2.0 --out "$RF/partition_20260924_v17b_$s" 2>&1 | grep -E "GATES|gates:|Traceback|Error|REFUSED" | tail -3
  echo "== END $s exit ${PIPESTATUS[0]}"
done
for f in 04 08 12; do
  echo "== START lobe f$f"
  python c1_tracked_run_v2.py --retries 2 --authority "R86-2 (ADQ-85)" \
    --why "lake lobe pass candidate frac 0.$f on LP (lakes only, on partition v17b; plates first)" \
    -- l3_lake_lobe_v1.py --slug lp --base "$RF/partition_20260924_v17b_lp" --frac 0.$f --out "$RF/lake_lobe_20260924_lp_f$f" 2>&1 | grep -E "GATES|Traceback|Error|REFUSED|^lake " | tail -8
  echo "== END lobe f$f exit ${PIPESTATUS[0]}"
done
python plates_lake_lobe_decision_v1.py --slug lp --base "$RF/partition_20260924_v17b_lp" --tag v1 \
  --gens "$RF/lake_lobe_20260924_lp_f04" "$RF/lake_lobe_20260924_lp_f08" "$RF/lake_lobe_20260924_lp_f12" 2>&1 | tail -2
echo "== CHAIN E DONE"
