#!/usr/bin/env bash
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
rm -rf "$SP/p_D"
for i in 1 2 3 4; do python -X faulthandler l3_mountain_lem_v10.py --slug lp --field "$SP/ufv9_lp_test" --window 384 3264 1024 1024 --iso-mode fine --out "$SP/p_D" --work "$SP/p_D_work" --tag proto_fjord > "$SP/_pD.log" 2>&1 && break; echo "D attempt $i failed"; tail -4 "$SP/_pD.log"; done
grep -E "v10 uplands|tile " "$SP/_pD.log" | tail -4
grep -A7 '"gates"' "$SP/_pD.log" | head -8
echo PROTO_D_DONE
