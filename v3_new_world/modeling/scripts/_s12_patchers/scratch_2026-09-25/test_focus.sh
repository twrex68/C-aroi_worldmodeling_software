#!/usr/bin/env bash
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
rm -rf "$SP/ufv6_lp_test" "$SP/t_Dfocus" "$SP/t_Dfocus_work"
for i in 1 2 3 4; do python l3_uplift_field_v6.py --slug lp --part ../intermediates/rf1/partition_20260924_v17d_lp --ruled ../intermediates/rf1/range_types_ruled_20260925_v4 --atlas ../intermediates/rf1/range_atlas_20260924_v1 --out "$SP/ufv6_lp_test" > "$SP/_c.log" 2>&1 && break; echo "C attempt $i failed"; rm -rf "$SP/ufv6_lp_test"; done
grep "R91" "$SP/_c.log"
for i in 1 2 3 4; do python l3_mountain_lem_v6.py --slug lp --field "$SP/ufv6_lp_test" --window 2100 4850 600 700 --out "$SP/t_Dfocus" --work "$SP/t_Dfocus_work" --tag focus > "$SP/_d.log" 2>&1 && break; echo "D attempt $i failed"; done
grep -E "gates|protection" "$SP/_d.log" | head -3
echo FOCUS_DONE
