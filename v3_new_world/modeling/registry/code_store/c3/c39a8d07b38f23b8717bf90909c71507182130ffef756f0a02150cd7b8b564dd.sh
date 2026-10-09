#!/usr/bin/env bash
# scratch prototype: ET northern plains window -- D v12 -> E v2 -> F v3 (canyons, super river, variety, island cliffs) -> integrity v2 -> QA v2
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
FLD="$SP/ufv10_et_test"; PART=partition_20260925_v17e_ela_tarem; S=ela_tarem
run() { for i in 1 2 3 4 5 6; do "$@" > "$SP/_pet_last.log" 2>&1 && { tail -14 "$SP/_pet_last.log"; return 0; }; echo "attempt $i failed"; tail -3 "$SP/_pet_last.log"; grep -q REFUSED "$SP/_pet_last.log" && return 1; done; return 1; }
rm -rf "$SP/pet_D" "$SP/pet_E" "$SP/pet_F" "$SP/pet_I" "$SP/pet_Q"
echo "== D"; run python -X faulthandler l3_mountain_lem_v12.py --slug $S --field "$FLD" --window 256 384 2048 3072 --iso-mode fine --max-steps 300 --workers 6 --out "$SP/pet_D" --work "$SP/pet_D_w" --tag pet
echo "== E"; run python -X faulthandler l3_glacial_v2.py --slug $S --field "$FLD" --lem "$SP/pet_D" --out "$SP/pet_E"
echo "== F"; run python -X faulthandler l3_plains_stage_v3.py --slug $S --field "$FLD" --lem "$SP/pet_D" --glacial "$SP/pet_E" --out "$SP/pet_F" --plains-variety --canyons large,medium --super-rivers 1 --cliff-island 0.20
echo "== I"; run python -X faulthandler l3_drainage_integrity_v2.py --slug $S --heights "$SP/pet_F/${S}_elev_v17.npy" --origin 256 384 --partition $PART --field "$FLD" --out "$SP/pet_I"
echo "== Q"; run python -X faulthandler c1_terrain_routing_qa_v2.py --slug $S --heights "$SP/pet_I/${S}_elev_integrity.npy" --origin 256 384 --partition $PART --lem "$SP/pet_D" --field "$FLD" --sinks "$SP/pet_I/${S}_integrity_sinks.npy" --basins "$SP/pet_I/${S}_integrity_basins.npy" --out "$SP/pet_Q"
echo PET_DONE
