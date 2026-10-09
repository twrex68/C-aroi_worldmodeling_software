#!/usr/bin/env bash
# agent_A (2026-09-26, untracked EVIDENCE): the FINAL window runs with scripts/l3_mountain_lem_v19.py (generated once by
# _s12_patchers/make_mountain_lem_v19.py). Fresh work folders seeded with the v18 tiles (et_c4_final, lp_l148_final,
# et_lones_final) or empty (lp_pass_final); each set: v18 (the reference, resumed or run), v19 flags off (null), v19 flags.
A="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_A"
D19="l3_mountain_lem_v19.py"
cd "$(dirname "$0")"
echo "== ET corridor 4 $(date +%H:%M:%S)"
bash run_window.sh ela_tarem uplift_field_20260926_v4_ela_tarem 3388 3746 400 400 "$A/et_c4_final" "$D19" final "v19off:" "v19ps:--pass-saddles" "v19both:--pass-saddles,--lone-prominence"
echo "== LP lone 148 $(date +%H:%M:%S)"
bash run_window.sh lp uplift_field_20260926_v4_lp 1791 5958 350 350 "$A/lp_l148_final" "$D19" final "v19off:" "v19lp:--lone-prominence" "v19lplow:--lone-prominence,--lone-prominence-mode,lower"
echo "== ET lones 16 and 25 $(date +%H:%M:%S)"
bash run_window.sh ela_tarem uplift_field_20260926_v4_ela_tarem 2700 3050 500 400 "$A/et_lones_final" "$D19" final "v19off:" "v19lp:--lone-prominence"
echo "== LP pass complexes (classes 7 + 9 interleaved) $(date +%H:%M:%S)"
bash run_window.sh lp uplift_field_20260926_v4_lp 2050 5400 400 550 "$A/lp_pass_final" "$D19" final "v19off:" "v19ps:--pass-saddles"
echo "== ALL DONE $(date +%H:%M:%S)"
