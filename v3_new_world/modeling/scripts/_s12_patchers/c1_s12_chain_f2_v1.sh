#!/usr/bin/env bash
# S12 chain F2 (R87-1, R87-3): lake lobe pass v2 (perched-lake hold) at 8% -> partition v17d on the nine lake sheets; Stage C on LP + Ela Tarem.
cd "$(dirname "$0")"
RF="../intermediates/rf1"
for s in lp ela_tarem alturasia arisca_ulthwain kal_torith kal_ushar karas_guran kethara maris; do
  echo "== START lobe $s"
  python c1_tracked_run_v2.py --retries 2 --authority "R87-1 (ADQ-86: 8%)" \
    --why "partition v17d for $s: lake lobe pass v2 at 8% on partition v17b (lakes only; perched-lake hold after the v17c ring-seal failures)" \
    -- l3_lake_lobe_v2.py --slug $s --base "$RF/partition_20260924_v17b_$s" --frac 0.08 --out "$RF/partition_20260924_v17d_$s" 2>&1 | grep -E "GATES|Traceback|Error|REFUSED" | tail -3
  echo "== END lobe $s exit ${PIPESTATUS[0]}"
done
for s in lp ela_tarem; do
  echo "== START stageC $s"
  python c1_tracked_run_v2.py --retries 2 --authority "R85 (architecture §C); R87-3 (ADQ-88 polarity)" \
    --why "Stage C uplift fields for $s on partition v17d (inputs to the Stage D sweep, R87-2)" \
    -- l3_uplift_field_v1.py --slug $s --part "$RF/partition_20260924_v17d_$s" --out "$RF/uplift_field_20260924_v1_$s" 2>&1 | grep -E "ranges tabled|Traceback|Error|REFUSED" | tail -3
  echo "== END stageC $s exit ${PIPESTATUS[0]}"
done
echo "== CHAIN F2 DONE"
