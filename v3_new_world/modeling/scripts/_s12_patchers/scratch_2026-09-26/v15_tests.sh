#!/usr/bin/env bash
# Scratch (2026-09-26): Stage C v15 on ET (canyon apron 0.3, enclosed margin valleys up to 5,000 km2), then driver v13 on
# the large-canyon window and the starburst window.
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
RF=../intermediates/rf1
if [ ! -f "$SP/ufv15_et/ela_tarem_uplift_table.json" ]; then
  rm -rf "$SP/ufv15_et"
  python l3_uplift_field_v15.py --slug ela_tarem --part $RF/partition_20260925_v17e_ela_tarem --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1 \
    --ranges $RF/ranges_20260925_v4_ela_tarem --extra $RF/partition_20260925_v17e_ela_tarem/promotion.json --lone-uplands --island-uplands --release-upland-passes \
    --canyons large,medium --lc-sigma-km 45 --lc-k 3.0 --canyon-apron 0.3 --hole-max-margin-km2 5000 --out "$SP/ufv15_et" > "$SP/ufv15_et.log" 2>&1
  echo "stage C exit $?"
fi
COMMON="--slug ela_tarem --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 3 --upland-steps 300 --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --field $SP/ufv15_et"
python l3_mountain_lem_v13.py $COMMON --window 1300 2060 480 560 --out "$SP/can15" --work "$SP/_wcan15" > "$SP/can15.log" 2>&1 &
python l3_mountain_lem_v13.py $COMMON --window 5090 3770 340 360 --out "$SP/star15" --work "$SP/_wstar15" > "$SP/star15.log" 2>&1 &
wait
echo "D windows done"
