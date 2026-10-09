#!/usr/bin/env bash
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
until grep -q "PF2_D_DONE" "$SP/proto_fjord2.log" 2>/dev/null; do sleep 20; done
bash "$SP/proto_fjord2_rest.sh" > "$SP/proto_fjord2_rest.log" 2>&1
