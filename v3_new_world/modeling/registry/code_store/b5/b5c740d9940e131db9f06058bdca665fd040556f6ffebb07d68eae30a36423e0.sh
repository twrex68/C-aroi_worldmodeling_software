#!/usr/bin/env bash
# scratch prototype: Stage D v12 (transient uplands) fine grid on the LP fjord window, then E v2, F v3, integrity v2, QA
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
run() { for i in 1 2 3 4 5 6; do "$@" > "$SP/_pf2_last.log" 2>&1 && { tail -30 "$SP/_pf2_last.log"; return 0; }; echo "attempt $i failed"; tail -3 "$SP/_pf2_last.log"; grep -q REFUSED "$SP/_pf2_last.log" && return 1; done; return 1; }
echo "== D"; run python -X faulthandler l3_mountain_lem_v12.py --slug lp --field "$SP/ufv10_lp_test" --window 384 3264 1024 1024 --iso-mode fine --max-steps 300 --workers 6 --upl-t 1:15 --out "$SP/pf2_D" --work "$SP/pf2_D_w" --tag pf2
echo PF2_D_DONE
