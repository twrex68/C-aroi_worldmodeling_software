#!/usr/bin/env bash
# scratch prototype continuation: E v2 (two fjord-trough variants) -> F v3 -> integrity v2 -> routing QA -> review plates
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad"
FLD="$SP/ufv10_lp_test"; PART=partition_20260924_v17d_lp
run() { for i in 1 2 3 4 5 6; do "$@" > "$SP/_pf2_last.log" 2>&1 && { tail -12 "$SP/_pf2_last.log"; return 0; }; echo "attempt $i failed"; tail -3 "$SP/_pf2_last.log"; grep -q REFUSED "$SP/_pf2_last.log" && return 1; done; return 1; }
for V in a b; do
  if [ $V = a ]; then TS="--fjord-w0 1.5 --fjord-wmax 3.5 --fjord-g0 100 --fjord-gmax 600 --fjord-rcap 0.4"; else TS="--fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5"; fi
  rm -rf "$SP/pf2_E$V" "$SP/pf2_F$V" "$SP/pf2_I$V" "$SP/pf2_Q$V"
  echo "== E$V"; run python -X faulthandler l3_glacial_v2.py --slug lp --field "$FLD" --lem "$SP/pf2_D" --out "$SP/pf2_E$V" $TS
  echo "== F$V"; run python -X faulthandler l3_plains_stage_v3.py --slug lp --field "$FLD" --lem "$SP/pf2_D" --glacial "$SP/pf2_E$V" --out "$SP/pf2_F$V" --plains-variety --cliff-island 0.20
  echo "== I$V"; run python -X faulthandler l3_drainage_integrity_v2.py --slug lp --heights "$SP/pf2_F$V/lp_elev_v17.npy" --origin 384 3264 --partition $PART --field "$FLD" --out "$SP/pf2_I$V"
  echo "== Q$V"; run python -X faulthandler c1_terrain_routing_qa_v2.py --slug lp --heights "$SP/pf2_I$V/lp_elev_integrity.npy" --origin 384 3264 --partition $PART --lem "$SP/pf2_D" --field "$FLD" --sinks "$SP/pf2_I$V/lp_integrity_sinks.npy" --basins "$SP/pf2_I$V/lp_integrity_basins.npy" --out "$SP/pf2_Q$V"
done
echo PF2_REST_DONE
