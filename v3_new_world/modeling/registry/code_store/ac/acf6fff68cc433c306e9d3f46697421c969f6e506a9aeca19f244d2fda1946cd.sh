#!/usr/bin/env bash
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
rm -rf "$SP/ufv8_lp_test" "$SP/t_Dfine" "$SP/t_Dfine_work"
for i in 1 2 3 4; do python l3_uplift_field_v8.py --slug lp --part ../intermediates/rf1/partition_20260924_v17d_lp --ruled ../intermediates/rf1/range_types_ruled_20260925_v4 --atlas ../intermediates/rf1/range_atlas_20260924_v1 --out "$SP/ufv8_lp_test" > "$SP/_c8.log" 2>&1 && break; echo "C attempt $i failed"; rm -rf "$SP/ufv8_lp_test"; done
echo "C done"
for i in 1 2 3 4; do python l3_mountain_lem_v9.py --slug lp --field "$SP/ufv8_lp_test" --window 2112 4992 1024 1024 --iso-mode fine --out "$SP/t_Dfine" --work "$SP/t_Dfine_work" --tag fine > "$SP/_d9.log" 2>&1 && break; echo "D attempt $i failed"; tail -3 "$SP/_d9.log"; done
grep -A7 '"gates"' "$SP/_d9.log" | head -8; grep "tile" "$SP/_d9.log" | tail -3
echo FINE_DONE
