#!/usr/bin/env bash
# Scratch (2026-09-26): R98 islands on Stage C v13 (size-scaled peaks, highland centres): island 6 window, carving T 4 (as built) vs 10 Myr
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
mkdir -p "$SP/isl_tests"
COMMON="--slug ela_tarem --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 3 --upland-steps 300 --family-rough --family-rough-v 2 --window 880 4130 440 520 --field $SP/ufv13_lc45"
for T in 4 10; do
  [ -f "$SP/isl_tests/T$T/ela_tarem_lem.npy" ] && continue
  echo "== T$T $(date +%H:%M:%S)"
  python l3_mountain_lem_v13.py $COMMON --upl-t 2:25,3:$T --out "$SP/isl_tests/T$T" --work "$SP/isl_tests/_wT$T" > "$SP/isl_tests/T$T.log" 2>&1
  echo "   exit $? $(date +%H:%M:%S)"
done
