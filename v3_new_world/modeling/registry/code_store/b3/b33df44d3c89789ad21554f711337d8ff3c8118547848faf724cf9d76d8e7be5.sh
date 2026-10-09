#!/usr/bin/env bash
# Scratch (2026-09-26): ET-R07 combing tests, second set (untracked; evidence for the fix).
#   E  A + lithologic heterogeneity (k_mult x exp(0.5 n), n at 16/8/4 km)
#   F  E + uplift heterogeneity (x (1 + 0.3 n), n at 24/12/6 km)
#   G  A with --iso-mode coarse (the anisotropy effect)
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad/r07_tests"
FLD="../intermediates/rf1/uplift_field_20260926_v1_ela_tarem"
WIN="6060 3480 380 470"
PART=partition_20260925_v17e_ela_tarem
mkdir -p "$SP"
V=_s12_patchers/scratch_2026-09-26/make_field_variant.py
[ -d "$SP/field_k" ] || python $V "$FLD" ela_tarem $PART "$SP/field_k" --window $WIN --k-noise 0.5 --scales 16,8,4 > "$SP/field_k.log" 2>&1
[ -d "$SP/field_ku" ] || python $V "$FLD" ela_tarem $PART "$SP/field_ku_tmp" --window $WIN --k-noise 0.5 --scales 16,8,4 > "$SP/field_ku.log" 2>&1 && \
  python $V "$SP/field_ku_tmp" ela_tarem $PART "$SP/field_ku" --window $WIN --u-noise 0.3 --scales 24,12,6 --seed 11 >> "$SP/field_ku.log" 2>&1
run() {
  tag=$1; iso=$2; shift 2
  [ -f "$SP/$tag/ela_tarem_lem.npy" ] && return
  rm -rf "$SP/$tag"
  echo "== $tag $(date +%H:%M:%S)"
  python l3_mountain_lem_v12.py --slug ela_tarem --window $WIN --iso-mode $iso --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 \
    --max-steps 600 --workers 1 --upland-steps 300 --family-rough --out "$SP/$tag" --work "$SP/_w$tag" "$@" > "$SP/$tag.log" 2>&1
  echo "   exit $? $(date +%H:%M:%S)"
}
run E fine --field "$SP/field_k"
run F fine --field "$SP/field_ku"
run G coarse --field "$FLD"
echo "== R07 TESTS 2 DONE $(date +%H:%M:%S)"
