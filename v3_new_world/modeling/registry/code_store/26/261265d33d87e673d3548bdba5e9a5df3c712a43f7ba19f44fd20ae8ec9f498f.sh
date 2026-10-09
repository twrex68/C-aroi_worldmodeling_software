#!/usr/bin/env bash
# agent_A v20 (2026-09-26, untracked EVIDENCE): the FINAL window runs with scripts/l3_mountain_lem_v20.py (generated once
# by _s12_patchers/make_mountain_lem_v20.py), each window in a FRESH folder A/v20/final/<window> whose work folder is a
# copy of the earlier tiles (v18 tiles; on the LP pass window 2 of the 3 are v19 --pass-saddles tiles, so the null run
# RECOMPUTES them). References: the earlier finals (v18, v19) in A/<window>_final (same arguments).
A="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_A"
SCR="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
cd "$SCR"
export PYTHONPATH="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
RF="../intermediates/rf1"
go() {  # window-key slug field "y0 x0 h w" seed  name:flags ...
  local WK="$1" SLUG="$2" FLDG="$3" WIN="$4" SEED="$5"; shift 5
  local SP="$A/v20/final/$WK"; mkdir -p "$SP"
  [ -d "$SP/work" ] || cp -r "$SEED" "$SP/work"
  local ARGS="--slug $SLUG --field $RF/$FLDG --work $SP/work --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 2 --upland-steps 300 --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --window $WIN"
  for spec in "$@"; do
    local nm="${spec%%:*}"; local fl="${spec#*:}"
    [ -d "$SP/$nm" ] && { echo "== $WK $nm exists, skipped"; continue; }
    for try in 1 2; do
      echo "== $WK $nm try $try $(date +%H:%M:%S)"
      python l3_mountain_lem_v20.py $ARGS --out "$SP/$nm" --tag "$nm" ${fl//,/ } >> "$SP/$nm.log" 2>&1
      rc=$?; echo "exit $rc"
      [ $rc -eq 0 ] && break
      [ -d "$SP/$nm" ] && mv "$SP/$nm" "$SP/$nm.crash$try"
    done
  done
}
go et_c4 ela_tarem uplift_field_20260926_v4_ela_tarem "3388 3746 400 400" "$A/et_c4/work_v18_tiles" "v20off:" "v20ps:--pass-saddles" "v20both:--pass-saddles,--lone-prominence"
go lp_l148 lp uplift_field_20260926_v4_lp "1791 5958 350 350" "$A/lp_l148_final/work" "v20off:" "v20lp:--lone-prominence" "v20lplow:--lone-prominence,--lone-prominence-mode,lower"
go et_lones ela_tarem uplift_field_20260926_v4_ela_tarem "2700 3050 500 400" "$A/et_lones_final/work" "v20off:" "v20lp:--lone-prominence"
go lp_pass lp uplift_field_20260926_v4_lp "2050 5400 400 550" "$A/lp_pass_final/work" "v20off:" "v20ps:--pass-saddles"
echo "== ALL DONE $(date +%H:%M:%S)"
