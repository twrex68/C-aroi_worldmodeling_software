#!/usr/bin/env bash
# Scratch (2026-09-26): R95 lone-cluster uplands, second set: erodibility x3 on the plateau (T 30 / 60), and x3 with a rough start
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad/lc_tests"
FLD="../intermediates/rf1/uplift_field_20260926_v1_ela_tarem"; PART=partition_20260925_v17e_ela_tarem
V=_s12_patchers/scratch_2026-09-26/make_field_variant.py
WIN="1700 100 480 480"
[ -d "$SP/f_k3" ] || python $V "$FLD" ela_tarem $PART "$SP/f_k3" --upl-type 2 --window $WIN --k-scale 3.0 --compress > "$SP/f_k3.log" 2>&1
[ -d "$SP/f_k3z" ] || python $V "$FLD" ela_tarem $PART "$SP/f_k3z" --upl-type 2 --window $WIN --k-scale 3.0 --z-noise 60 --scales 12,6,3 --seed 51 --compress > "$SP/f_k3z.log" 2>&1
COMMON="--slug ela_tarem --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 3 --upland-steps 300 --family-rough --family-rough-v 2 --window $WIN"
run() { tag=$1; shift; [ -f "$SP/$tag/ela_tarem_lem.npy" ] && return; echo "== $tag $(date +%H:%M:%S)"; python l3_mountain_lem_v13.py $COMMON --out "$SP/$tag" --work "$SP/_w$tag" "$@" > "$SP/$tag.log" 2>&1; echo "   exit $? $(date +%H:%M:%S)"; }
run K3T30 --field "$SP/f_k3" --upl-t 2:30
run K3T60 --field "$SP/f_k3" --upl-t 2:60
run K3ZT30 --field "$SP/f_k3z" --upl-t 2:30
