#!/usr/bin/env bash
# Scratch (2026-09-26): driver v13 window validation -- the R07 window with family roughness v2 (expect ~ test I), and the
# large canyon window on the Stage C v13 test field (the inner gorge on the meander course).
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
COMMON="--slug ela_tarem --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 2 --upland-steps 300 --family-rough --family-rough-v 2"
echo "== V13R07 $(date +%H:%M:%S)"
[ -f "$SP/r07_tests/V13/ela_tarem_lem.npy" ] || python l3_mountain_lem_v13.py $COMMON --window 6060 3480 380 470 --field ../intermediates/rf1/uplift_field_20260926_v1_ela_tarem --out "$SP/r07_tests/V13" --work "$SP/r07_tests/_wV13" > "$SP/r07_tests/V13.log" 2>&1
echo "   exit $? $(date +%H:%M:%S)"
echo "== V13CAN $(date +%H:%M:%S)"
[ -f "$SP/can13/ela_tarem_lem.npy" ] || python l3_mountain_lem_v13.py $COMMON --window 1300 2060 480 560 --field "$SP/ufv13_test_et" --out "$SP/can13" --work "$SP/_wcan13" > "$SP/can13.log" 2>&1
echo "   exit $? $(date +%H:%M:%S)"
