#!/usr/bin/env bash
# Scratch (2026-09-26): ET-R07 test K = the v12 family roughness with NO uplift variation for family 3 (start relief only)
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad/r07_tests"
FLD="../intermediates/rf1/uplift_field_20260926_v1_ela_tarem"
echo "== K $(date +%H:%M:%S)"
cp _s12_patchers/scratch_2026-09-26/l3_mountain_lem_v12_scratch_fr3_nouvar.py ./_scratch_lem_k.py
python _scratch_lem_k.py --slug ela_tarem --window 6060 3480 380 470 --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 \
  --max-steps 600 --workers 1 --upland-steps 300 --family-rough --field "$FLD" --out "$SP/K" --work "$SP/_wK" > "$SP/K.log" 2>&1
echo "   exit $? $(date +%H:%M:%S)"
rm -f ./_scratch_lem_k.py
