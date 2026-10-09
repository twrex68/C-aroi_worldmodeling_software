#!/usr/bin/env bash
# S12 chain A (R85-3; R85-1 ADQ-81): sequential tracked runs, one at a time (R73-1).
#   1-4  Stage G v2 candidates on LP (self-similar: A_rms = 2.015 km x mult, bays to 40 km x mult)
#   5    engine v5 full-LP null regression (architecture §B)
#   6    ETOPO 2022 30" calibration windows (OPeNDAP subsets)
#   7    Stage A anchors on those windows
cd "$(dirname "$0")"
RF="../intermediates/rf1"
TR="python c1_tracked_run_v2.py --retries 2"
run() { echo "== START $1"; shift; "$@" 2>&1 | grep -E "GATES|gates:|Error|Traceback|REFUSED|bit_exact|done:|anchors written|provenance written|FAIL" | tail -6; echo "== END exit ${PIPESTATUS[0]}"; }
for m in 050 100 200 400; do
  mult=$(python -c "print(int('$m')/100)")
  run "feather v2 a$m" $TR --authority "R85-3 (R84-3/R84-4)" \
    --why "Stage G v2 candidate ${mult}x on LP (self-similar: A_rms 2.015 km x ${mult}, bays to 40 km x ${mult}; octave floor 4 px) after the v1 plates read as pixel sawtooth" \
    -- l3_shoreline_feather_v2.py --slug lp --mult $mult --out "$RF/shore_feather_20260924_lp_v2_a$m"
done
run "engine v5 null (full LP)" $TR --authority "R85-3 (architecture §B)" \
  --why "engine v5 null regression: every new option off == v4 bit-for-bit on the heights v14 LP re-pilot inputs" \
  -- c1_erosion_v5_null_lp_v1.py --out "$RF/erosion_v5_null_lp_20260924_v1"
run "etopo windows" $TR --authority "R85-1 (ADQ-81 a)" \
  --why "Stage A: ETOPO 2022 30in calibration windows per terrain family via NOAA OPeNDAP subsets" \
  -- c1_etopo_windows_v1.py --out "$RF/etopo2022_windows_20260924_v1"
run "dem anchors" $TR --authority "R85-1 (ADQ-81 a); architecture §A" \
  --why "Stage A anchors: per-family band relief, local relief, drainage density, crest continuity, hull deficit at 0.5-2 km/px" \
  -- c1_dem_anchors_v1.py --windows "$RF/etopo2022_windows_20260924_v1" --out "$RF/dem_anchors_20260924_v1"
echo "== CHAIN DONE"
