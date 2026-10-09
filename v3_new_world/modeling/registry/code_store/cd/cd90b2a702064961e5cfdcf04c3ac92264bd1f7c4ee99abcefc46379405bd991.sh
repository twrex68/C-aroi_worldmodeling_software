#!/usr/bin/env bash
# scratch: LP fjord candidate at the calibrated setting (v12: T 35 Myr, 60 km warp), fine grid, then E (variant b), F v4, I, Q
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
FLD="$SP/ufv10_lp_test"; PART=partition_20260924_v17d_lp
run() { for i in 1 2 3 4 5 6; do "$@" > "$SP/_pf3_last.log" 2>&1 && { tail -12 "$SP/_pf3_last.log"; return 0; }; echo "attempt $i failed"; tail -3 "$SP/_pf3_last.log"; grep -q REFUSED "$SP/_pf3_last.log" && return 1; done; return 1; }
rm -rf "$SP/pf3_D" "$SP/pf3_E" "$SP/pf3_F" "$SP/pf3_I" "$SP/pf3_Q"
echo "== D"; run python -X faulthandler l3_mountain_lem_v12.py --slug lp --field "$FLD" --window 384 3264 1024 1024 --iso-mode fine --max-steps 300 --workers 6 --out "$SP/pf3_D" --work "$SP/pf3_D_w" --tag pf3
echo "== E"; run python -X faulthandler l3_glacial_v2.py --slug lp --field "$FLD" --lem "$SP/pf3_D" --out "$SP/pf3_E" --fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5
echo "== F"; run python -X faulthandler l3_plains_stage_v4.py --slug lp --field "$FLD" --lem "$SP/pf3_D" --glacial "$SP/pf3_E" --out "$SP/pf3_F" --plains-variety --cliff-island 0.20
echo "== I"; run python -X faulthandler l3_drainage_integrity_v2.py --slug lp --heights "$SP/pf3_F/lp_elev_v17.npy" --origin 384 3264 --partition $PART --field "$FLD" --out "$SP/pf3_I"
echo "== Q"; run python -X faulthandler c1_terrain_routing_qa_v2.py --slug lp --heights "$SP/pf3_I/lp_elev_integrity.npy" --origin 384 3264 --partition $PART --lem "$SP/pf3_D" --field "$FLD" --sinks "$SP/pf3_I/lp_integrity_sinks.npy" --basins "$SP/pf3_I/lp_integrity_basins.npy" --out "$SP/pf3_Q"
echo PF3_DONE
