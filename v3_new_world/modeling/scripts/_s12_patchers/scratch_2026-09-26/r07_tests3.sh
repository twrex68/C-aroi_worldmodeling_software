#!/usr/bin/env bash
# Scratch (2026-09-26): ET-R07 combing tests, third set -- WITHOUT the v12 family roughness (no uplift variation):
#   H  start noise 40 m (12/6/3 km) only
#   I  H + lithologic heterogeneity (k_mult x exp(0.5 n), 16/8/4 km)
#   J  start noise 25 m at the tributary scale (4/2/1 km) + lithologic heterogeneity (16/8/4 km)
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad/r07_tests"
FLD="../intermediates/rf1/uplift_field_20260926_v1_ela_tarem"
WIN="6060 3480 380 470"
PART=partition_20260925_v17e_ela_tarem
V=_s12_patchers/scratch_2026-09-26/make_field_variant.py
mkdir -p "$SP"
[ -d "$SP/field_z" ] || python $V "$FLD" ela_tarem $PART "$SP/field_z" --window $WIN --z-noise 40 --scales 12,6,3 --seed 21 --compress > "$SP/field_z.log" 2>&1
[ -d "$SP/field_zk" ] || python $V "$FLD" ela_tarem $PART "$SP/field_zk" --window $WIN --z-noise 40 --k-noise 0.5 --scales 12,6,3 --seed 21 --compress > "$SP/field_zk.log" 2>&1
[ -d "$SP/field_z2k" ] || python $V "$FLD" ela_tarem $PART "$SP/field_z2k" --window $WIN --z-noise 25 --scales 4,2,1 --seed 31 --compress > "$SP/field_z2k.log" 2>&1
[ -d "$SP/field_z2k2" ] || python $V "$SP/field_z2k" ela_tarem $PART "$SP/field_z2k2" --window $WIN --k-noise 0.5 --scales 16,8,4 --seed 41 --compress >> "$SP/field_z2k.log" 2>&1
run() {
  tag=$1; shift
  [ -f "$SP/$tag/ela_tarem_lem.npy" ] && return
  rm -rf "$SP/$tag"
  echo "== $tag $(date +%H:%M:%S)"
  python l3_mountain_lem_v12.py --slug ela_tarem --window $WIN --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 \
    --max-steps 600 --workers 1 --upland-steps 300 --out "$SP/$tag" --work "$SP/_w$tag" "$@" > "$SP/$tag.log" 2>&1
  echo "   exit $? $(date +%H:%M:%S)"
}
run H --field "$SP/field_z"
run I --field "$SP/field_zk"
run J --field "$SP/field_z2k2"
echo "== R07 TESTS 3 DONE $(date +%H:%M:%S)"
