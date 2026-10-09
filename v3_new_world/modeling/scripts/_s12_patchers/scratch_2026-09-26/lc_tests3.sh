#!/usr/bin/env bash
# Scratch (2026-09-26): R95 lone-cluster uplands on Stage C v13 with --lc-sigma-km 45 --lc-k 3.0; driver v13 T 25 on the group-10002 window
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
RF=../intermediates/rf1
if [ ! -f "$SP/ufv13_lc45/ela_tarem_uplift_table.json" ]; then
  rm -rf "$SP/ufv13_lc45"
  python l3_uplift_field_v13.py --slug ela_tarem --part $RF/partition_20260925_v17e_ela_tarem --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1 \
    --ranges $RF/ranges_20260925_v4_ela_tarem --extra $RF/partition_20260925_v17e_ela_tarem/promotion.json --lone-uplands --island-uplands --release-upland-passes \
    --canyons large,medium --lc-sigma-km 45 --lc-k 3.0 --out "$SP/ufv13_lc45" > "$SP/ufv13_lc45.log" 2>&1
  echo "stage C exit $?"
fi
python l3_mountain_lem_v13.py --slug ela_tarem --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 3 --upland-steps 300 \
  --family-rough --family-rough-v 2 --window 1700 100 480 480 --field "$SP/ufv13_lc45" --upl-t 2:25 --out "$SP/lc_tests/S45K3T25" --work "$SP/lc_tests/_wS45K3T25" > "$SP/lc_tests/S45K3T25.log" 2>&1
echo "D exit $?"
