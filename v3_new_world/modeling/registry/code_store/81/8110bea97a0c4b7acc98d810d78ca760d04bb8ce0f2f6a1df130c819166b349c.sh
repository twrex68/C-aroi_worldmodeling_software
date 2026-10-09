#!/usr/bin/env bash
# Agent K: the driver v35 null proof, second round (v35 with the canyon-plateau guard): (1) v35 again on run1's Alturasia
# window (type-3 islands; compared with run1's v34 output); (2) v34 and v35 on an Ela Tarem window holding an R99 canyon
# plateau (type 4 with strata + its trunk: the guarded branch taken). The rollout chain v4's Stage D flags, --workers 4,
# one at a time, untracked.   bash k42b_null_v35.sh <run tag>
set -u
TAG="$1"
K="$(cd "$(dirname "$0")" && pwd)"
P="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding"
S="$P/v3_new_world/modeling/scripts"
RF="$P/v3_new_world/modeling/intermediates/rf1"
REGIONS="$RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json"
KIND_SET="hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35"
OUT="$K/null_v35/$TAG"
mkdir -p "$OUT"
COMMON=(--iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 4 --upland-steps 300
      --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence
      --upland-u-headroom --upland-peak-fit --pass-ramp --region-kinds "$REGIONS" --region-kind-set "$KIND_SET" --hill-headroom "margin=150;sloc=30")
ALT=(--slug alturasia --field "$RF/uplift_field_20260929_v1_alturasia" --window 2688 2688 320 320 --tag "null_v35_run1_v34")
ET=(--slug ela_tarem --field "$RF/uplift_field_20260927_v2_ela_tarem" --window 140 1690 240 260 --tag "null_v35_${TAG}_et")
cd "$S"
echo "== v35 alturasia $(date +%H:%M:%S)"
CEAROI_PROJECT="$P" PYTHONPATH="$S" python "$K/install/l3_mountain_lem_v35.py" "${COMMON[@]}" "${ALT[@]}" --out "$OUT/alt_v35" --work "$OUT/work_alt_v35" > "$OUT/alt_v35.log" 2>&1
echo "   exit $? $(date +%H:%M:%S)"
echo "== v34 ela_tarem $(date +%H:%M:%S)"
python l3_mountain_lem_v34.py "${COMMON[@]}" "${ET[@]}" --out "$OUT/et_v34" --work "$OUT/work_et_v34" > "$OUT/et_v34.log" 2>&1
echo "   exit $? $(date +%H:%M:%S)"
echo "== v35 ela_tarem $(date +%H:%M:%S)"
CEAROI_PROJECT="$P" PYTHONPATH="$S" python "$K/install/l3_mountain_lem_v35.py" "${COMMON[@]}" "${ET[@]}" --out "$OUT/et_v35" --work "$OUT/work_et_v35" > "$OUT/et_v35.log" 2>&1
echo "   exit $? $(date +%H:%M:%S)"
