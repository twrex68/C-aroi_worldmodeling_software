#!/usr/bin/env bash
# Scratch (2026-09-26): the ET-R07 dissected-range COMBING tests on a window (untracked; evidence for the fix).
#   A  the chain N4 settings (family roughness)            B  A + K x1 (Stage C gives the dissected family K x3)
#   C  A + channel initiation 30 km2 (Stage C: 10)          D  A on a FLAT start (alpha 0.2 toward the local base)
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad/r07_tests"
FLD="../intermediates/rf1/uplift_field_20260926_v1_ela_tarem"
WIN="6060 3480 380 470"
COMMON="--slug ela_tarem --window $WIN --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 1 --upland-steps 300 --family-rough"
mkdir -p "$SP"
[ -d "$SP/field_flat" ] || python _s12_patchers/scratch_2026-09-26/make_flat_start_field.py "$FLD" ela_tarem partition_20260925_v17e_ela_tarem "$SP/field_flat" 0.2 3 > "$SP/field_flat.log" 2>&1
run() {
  tag=$1; shift
  [ -f "$SP/$tag/ela_tarem_lem.npy" ] && return
  rm -rf "$SP/$tag"
  echo "== $tag $(date +%H:%M:%S)"
  python l3_mountain_lem_v12.py $COMMON --out "$SP/$tag" --work "$SP/_w$tag" "$@" > "$SP/$tag.log" 2>&1
  echo "   exit $? $(date +%H:%M:%S)"
}
run A --field "$FLD"
run B --field "$FLD" --family-carve 3:10:1.6:0.3333
run C --field "$FLD" --family-carve 3:30:1.6:1.0
run D --field "$SP/field_flat"
echo "== R07 TESTS DONE $(date +%H:%M:%S)"
