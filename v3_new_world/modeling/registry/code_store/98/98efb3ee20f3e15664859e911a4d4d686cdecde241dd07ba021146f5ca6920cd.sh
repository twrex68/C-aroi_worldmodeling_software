#!/usr/bin/env bash
# agent C (S12, 2026-09-26): Stage D driver v18 (UNCHANGED) on a window, UNTRACKED, into the scratch folder.
# The arguments are chain P3's Stage D arguments (c1_s12_chain_p3_v1.sh: chain P2's plus --plateau-hill-ceiling
# --plateau-hill-base-fit) with --workers 2 and --window.
#   run_driver.sh <field dir> <outname> <y0> <x0> <h> <w>
SC="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
AC="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_C"
cd "$SC"
slug=ela_tarem
FLD="$1"; OUT="$AC/$2"; WORK="$AC/_work_$2"
echo "== START driver $2 $(date +%H:%M:%S)"
CMD=(python -u l3_mountain_lem_v18.py --slug $slug --field "$FLD" --out "$OUT" --work "$WORK" --iso-mode fine
     --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 2 --upland-steps 300
     --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit
     --window "$3" "$4" "$5" "$6" --tag "agentC_$2")
echo "${CMD[*]}"
"${CMD[@]}"
echo "== END exit $? $(date +%H:%M:%S)"
