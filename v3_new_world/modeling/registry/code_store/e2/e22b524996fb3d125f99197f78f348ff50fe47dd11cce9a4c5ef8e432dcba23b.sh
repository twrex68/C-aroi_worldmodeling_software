#!/usr/bin/env bash
# agent_J: Polnaria downstream of a Stage D run (untracked, scratch): the chain v3 lines with the NEW producer versions.
# usage: bash run_polnaria_downstream.sh <Stage D run name under runs/> <suffix> <pub subdir under S12_polnaria_v1>
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
RF="../intermediates/rf1"
J="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_J/runs"
LEMRUN="$1"; SUF="$2"; PUBSUB="$3"
slug=polnaria; PART=partition_20260925_v17e_polnaria
FLD="$J/uplift_field_v21_polnaria"; LEM="$J/$LEMRUN"
SG="$J/SG_$SUF"; GLA="$J/GLA_$SUF"; V17="$J/V17_$SUF"; INT="$J/INT_$SUF"; QA="$J/QA_$SUF"; PL="$J/PL_$SUF"; SITES="$J/SITES_$SUF"; HCC="$J/HCC_$SUF"
read Y0 X0 < <(python -c "import json,sys; w=json.load(open(sys.argv[1]))['window']; print(w[0], w[1])" "$LEM/report.json")
echo "== window origin $Y0 $X0"
run() { name="$1"; shift; echo "== START $name $(date +%T)"; "$@" > "$J/${name}_$SUF.log" 2>&1; rc=$?; echo "== END $name exit $rc $(date +%T)"; grep -E "Traceback|Error|REFUSED|gates" "$J/${name}_$SUF.log" | tail -4; return $rc; }
run seam python l3_seam_grade_v4.py --slug $slug --lem "$LEM" --field "$FLD" --part $RF/$PART --out "$SG" --apron-frac 0 --keep-share 0.10 --auto-crops 3 || exit 1
run glacial python l3_glacial_v3.py --slug $slug --field "$FLD" --lem "$SG" --out "$GLA" --fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5 || exit 1
run plains python l3_plains_stage_v7.py --slug $slug --field "$FLD" --lem "$SG" --glacial "$GLA" --out "$V17" --plains-variety --super-rivers 1 --cliff-island 0.20 || exit 1
run integrity python l3_drainage_integrity_v4.py --slug $slug --heights "$V17/${slug}_elev_v17.npy" --origin $Y0 $X0 --partition $PART --field "$FLD" --out "$INT" || exit 1
run qa python c1_terrain_routing_qa_v3.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --origin $Y0 $X0 --partition $PART --lem "$SG" --field "$FLD" \
    --sinks "$INT/${slug}_integrity_sinks.npy" --basins "$INT/${slug}_integrity_basins.npy" --out "$QA" || exit 1
run plates python plates_sheet_build_v4.py --slug $slug --v17 "$V17" --lem "$SG" --glacial "$GLA" --field "$FLD" --heights "$INT/${slug}_elev_integrity.npy" --pub-dir "S12_polnaria_v1/$PUBSUB" --out "$PL" || exit 1
run sites python c1_review_sites_v1.py --slug $slug --field "$FLD" --v17 "$V17" --integrity "$INT" --partition $PART --out "$SITES" || exit 1
run hcc python _s12_patchers/scratch_2026-09-26/hill_cap_check_v4.py --slug $slug --field "$FLD" --partition $PART --lem "$SG" --integrity "$INT" --out "$HCC" || exit 1
echo "== DOWNSTREAM $SUF DONE $(date +%T)"
