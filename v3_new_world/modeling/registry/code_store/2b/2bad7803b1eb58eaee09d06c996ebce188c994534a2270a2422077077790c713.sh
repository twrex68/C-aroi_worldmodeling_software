#!/usr/bin/env bash
# D27 window tests (2026-09-26, scratch EVIDENCE, untracked): the largest ET v4 plateau-hill patch held on the R19 cap
# (audit D27: near y6947 x3142). Three runs on the same window and the same work folder, so the v16 runs RESUME the v14
# tiles (the tile signature is unchanged by v16):
#   v14      -- the candidate driver (reference)
#   v16 off  -- l3_mountain_lem_v16 without --plateau-hill-ceiling: must be bit-identical to v14 (the null path)
#   v16 on   -- with --plateau-hill-ceiling: the D27 repair
# then d27_window_measure.py compares them and renders the pair at physical proportions.
cd "$(dirname "$0")/../.."
RF="../intermediates/rf1"
SP="$1"
mkdir -p "$SP"
FLD="$RF/uplift_field_20260926_v4_ela_tarem"
Y0=6750; X0=2950; HH=400; WW=400
ARGS="--slug ela_tarem --field $FLD --work $SP/work --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 2 --upland-steps 300 --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --window $Y0 $X0 $HH $WW"
echo "== v14 $(date +%H:%M:%S)"
python l3_mountain_lem_v14.py $ARGS --out "$SP/v14" --tag d27_v14 > "$SP/v14.log" 2>&1; echo "exit $?"
echo "== v16 off $(date +%H:%M:%S)"
python l3_mountain_lem_v16.py $ARGS --out "$SP/v16off" --tag d27_v16off > "$SP/v16off.log" 2>&1; echo "exit $?"
echo "== v16 on $(date +%H:%M:%S)"
python l3_mountain_lem_v16.py $ARGS --out "$SP/v16on" --tag d27_v16on --plateau-hill-ceiling > "$SP/v16on.log" 2>&1; echo "exit $?"
echo "== measure $(date +%H:%M:%S)"
python _s12_patchers/scratch_2026-09-26/d27_window_measure.py "$SP" $Y0 $X0 $HH $WW > "$SP/measure.log" 2>&1; echo "exit $?"
cat "$SP/measure.log"
echo "== D27 WINDOW TESTS DONE $(date +%H:%M:%S)"
