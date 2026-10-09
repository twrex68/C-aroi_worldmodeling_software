#!/usr/bin/env bash
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
RF=../intermediates/rf1; PART=partition_20260925_v17e_ela_tarem; S=ela_tarem; FLD="$SP/ufv12_et_test"
rm -rf "$FLD" "$SP/pcan2_D" "$SP/pcan2_D_w"
for i in 1 2 3 4 5; do python -X faulthandler l3_uplift_field_v12.py --slug $S --part $RF/$PART --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1 --ranges $RF/ranges_20260925_v4_ela_tarem --extra $RF/$PART/promotion.json --lone-uplands --island-uplands --release-upland-passes --canyons large,medium --out "$FLD" > "$SP/_c12et.log" 2>&1 && break; echo "C attempt $i failed"; rm -rf "$FLD"; done
for i in 1 2 3 4; do python -X faulthandler l3_mountain_lem_v12.py --slug $S --field "$FLD" --window 1250 2050 560 600 --iso-mode fine --max-steps 300 --workers 6 --out "$SP/pcan2_D" --work "$SP/pcan2_D_w" --tag pcan2 > "$SP/_pcan2.log" 2>&1 && break; echo "D attempt $i failed"; done
grep -E "canyon plateaus" "$SP/_pcan2.log" | cut -c1-400
echo PCAN2_DONE
