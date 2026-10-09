#!/usr/bin/env bash
# agent_A v20 scratch (2026-09-26, untracked EVIDENCE): v20 window runs, one folder per window, the work folder seeded
# with a COPY of the earlier v18 tiles (never moved); the v18 and v19 references are the earlier final runs (same driver
# files, same arguments). Driver args = chain P2 / Q3's Stage D line + chain Q4's D27 flags, --workers 2.
#   bash run_v20.sh <driver_v20.py> <tag> <window key> <name:flags> [...]
#   window keys: lp_pass | et_c4 | lp_l148 | et_lones | lp_pass_null | et_c4_null (separate work copies for the null runs)
SCR="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
A="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_A"
D20="$1"; TAG="$2"; WK="$3"; shift 3
case "$WK" in
  lp_pass)  SLUG=lp;        FLDG=uplift_field_20260926_v4_lp;        WIN="2050 5400 400 550"; SEED="$A/lp_pass_final/work" ;;
  et_c4)    SLUG=ela_tarem; FLDG=uplift_field_20260926_v4_ela_tarem; WIN="3388 3746 400 400"; SEED="$A/et_c4/work_v18_tiles" ;;
  lp_l148)  SLUG=lp;        FLDG=uplift_field_20260926_v4_lp;        WIN="1791 5958 350 350"; SEED="$A/lp_l148_final/work" ;;
  et_lones) SLUG=ela_tarem; FLDG=uplift_field_20260926_v4_ela_tarem; WIN="2700 3050 500 400"; SEED="$A/et_lones_final/work" ;;
  lp_pass_null) SLUG=lp;    FLDG=uplift_field_20260926_v4_lp;        WIN="2050 5400 400 550"; SEED="$A/lp_pass_final/work" ;;
  et_c4_null)   SLUG=ela_tarem; FLDG=uplift_field_20260926_v4_ela_tarem; WIN="3388 3746 400 400"; SEED="$A/et_c4/work_v18_tiles" ;;
esac
SP="$A/v20/$WK"
mkdir -p "$SP"
[ -d "$SP/work" ] || cp -r "$SEED" "$SP/work"
cd "$SCR"
export PYTHONPATH="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
RF="../intermediates/rf1"
ARGS="--slug $SLUG --field $RF/$FLDG --work $SP/work --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 2 --upland-steps 300 --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --window $WIN"
for spec in "$@"; do
  nm="${spec%%:*}_$TAG"; fl="${spec#*:}"
  [ -d "$SP/$nm" ] && { echo "== $nm exists, skipped"; continue; }
  for try in 1 2; do
    echo "== $WK $nm try $try $(date +%H:%M:%S)"
    python "$D20" $ARGS --out "$SP/$nm" --tag "$nm" ${fl//,/ } >> "$SP/$nm.log" 2>&1
    rc=$?; echo "exit $rc"
    [ $rc -eq 0 ] && break
    [ -d "$SP/$nm" ] && mv "$SP/$nm" "$SP/$nm.crash$try"
  done
done
echo "== DONE $WK $(date +%H:%M:%S)"
