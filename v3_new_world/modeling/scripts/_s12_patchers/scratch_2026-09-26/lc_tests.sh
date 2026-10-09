#!/usr/bin/env bash
# Scratch (2026-09-26): R95 lone-cluster upland carving time on the group-10002 window (driver v13, fr:2): T 8 (as built) vs 20 vs 30 Myr
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad/lc_tests"
mkdir -p "$SP"
COMMON="--slug ela_tarem --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 3 --upland-steps 300 --family-rough --family-rough-v 2 --window 1700 100 480 480 --field ../intermediates/rf1/uplift_field_20260926_v1_ela_tarem"
for T in 8 20 30; do
  [ -f "$SP/T$T/ela_tarem_lem.npy" ] && continue
  echo "== T$T $(date +%H:%M:%S)"
  python l3_mountain_lem_v13.py $COMMON --upl-t 2:$T --out "$SP/T$T" --work "$SP/_wT$T" > "$SP/T$T.log" 2>&1
  echo "   exit $? $(date +%H:%M:%S)"
done
