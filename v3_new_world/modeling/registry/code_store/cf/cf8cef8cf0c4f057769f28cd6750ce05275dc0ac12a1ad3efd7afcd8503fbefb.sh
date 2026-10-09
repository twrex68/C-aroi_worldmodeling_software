#!/usr/bin/env bash
# scratch test of Stage D v6 -> E v1 -> F v1 on one LP window (not tracked; scratch outputs only)
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
run() {  # retry on host crashes
  for i in 1 2 3 4; do
    "$@" > "$SP/_last.log" 2>&1; e=$?
    if [ $e -eq 0 ]; then cat "$SP/_last.log" | tail -40; return 0; fi
    echo "attempt $i exit $e"; tail -6 "$SP/_last.log"
    grep -q "REFUSED" "$SP/_last.log" && return 1
  done
  return 1
}
rm -rf "$SP/t_D" "$SP/t_E" "$SP/t_F" "$SP/t_PL"
echo "== C"; run python -X faulthandler l3_uplift_field_v6.py --slug lp --part ../intermediates/rf1/partition_20260924_v17d_lp --ruled ../intermediates/rf1/range_types_ruled_20260925_v4 --atlas ../intermediates/rf1/range_atlas_20260924_v1 --out "$SP/ufv6_lp_test"
echo "== D"; run python -X faulthandler l3_mountain_lem_v6.py --slug lp --field "$SP/ufv6_lp_test" --window 1000 3300 1600 2300 --out "$SP/t_D" --work "$SP/t_D_work" --tag test
echo "== E"; run python -X faulthandler l3_glacial_v1.py --slug lp --field "$SP/ufv6_lp_test" --lem "$SP/t_D" --out "$SP/t_E"
echo "== F"; run python -X faulthandler l3_plains_stage_v1.py --slug lp --field "$SP/ufv6_lp_test" --lem "$SP/t_D" --glacial "$SP/t_E" --out "$SP/t_F"
echo "== PLATES"; run python -X faulthandler plates_sheet_build_v1.py --slug lp --v17 "$SP/t_F" --lem "$SP/t_D" --glacial "$SP/t_E" --field "$SP/ufv6_lp_test" --out "$SP/t_PL" --no-publish
echo "== DONE"
