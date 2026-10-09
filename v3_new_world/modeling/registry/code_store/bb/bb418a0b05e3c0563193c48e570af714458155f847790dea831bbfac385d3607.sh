#!/usr/bin/env bash
# scratch prototype v2: ET northern plains -- C v11 (canyon plateaus) -> D v12 -> E v2 -> F v4 -> integrity v2 -> QA v2
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
RF=../intermediates/rf1; PART=partition_20260925_v17e_ela_tarem; S=ela_tarem; FLD="$SP/ufv11_et_test"
run() { for i in 1 2 3 4 5 6; do "$@" > "$SP/_pet2_last.log" 2>&1 && { tail -14 "$SP/_pet2_last.log"; return 0; }; echo "attempt $i failed"; tail -3 "$SP/_pet2_last.log"; grep -q REFUSED "$SP/_pet2_last.log" && return 1; done; return 1; }
rm -rf "$FLD" "$SP/pet2_D" "$SP/pet2_D_w" "$SP/pet2_E" "$SP/pet2_F" "$SP/pet2_I" "$SP/pet2_Q"
echo "== C"; for i in 1 2 3 4 5; do python -X faulthandler l3_uplift_field_v11.py --slug $S --part $RF/$PART --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1 --ranges $RF/ranges_20260925_v4_ela_tarem --extra $RF/$PART/promotion.json --lone-uplands --island-uplands --release-upland-passes --canyons large,medium --out "$FLD" > "$SP/_c11et.log" 2>&1 && break; echo "C attempt $i failed"; tail -3 "$SP/_c11et.log"; rm -rf "$FLD"; done; grep "v9 uplands" "$SP/_c11et.log" | cut -c1-1500
echo "== D"; run python -X faulthandler l3_mountain_lem_v12.py --slug $S --field "$FLD" --window 256 384 2048 3072 --iso-mode fine --max-steps 300 --workers 6 --out "$SP/pet2_D" --work "$SP/pet2_D_w" --tag pet2
echo "== E"; run python -X faulthandler l3_glacial_v2.py --slug $S --field "$FLD" --lem "$SP/pet2_D" --out "$SP/pet2_E"
echo "== F"; run python -X faulthandler l3_plains_stage_v4.py --slug $S --field "$FLD" --lem "$SP/pet2_D" --glacial "$SP/pet2_E" --out "$SP/pet2_F" --plains-variety --super-rivers 1 --cliff-island 0.20
echo "== I"; run python -X faulthandler l3_drainage_integrity_v2.py --slug $S --heights "$SP/pet2_F/${S}_elev_v17.npy" --origin 256 384 --partition $PART --field "$FLD" --out "$SP/pet2_I"
echo "== Q"; run python -X faulthandler c1_terrain_routing_qa_v2.py --slug $S --heights "$SP/pet2_I/${S}_elev_integrity.npy" --origin 256 384 --partition $PART --lem "$SP/pet2_D" --field "$FLD" --sinks "$SP/pet2_I/${S}_integrity_sinks.npy" --basins "$SP/pet2_I/${S}_integrity_basins.npy" --out "$SP/pet2_Q"
echo PET2_DONE
