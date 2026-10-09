#!/usr/bin/env bash
# agent_I scratch launcher: four untracked l3_seam_grade_v2 runs (outputs under scratch/agent_I/runs_v3/<tag>)
# usage: bash launch_v2.sh <tag>
TAG="${1:?tag}"
S="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_I"
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts" || exit 1
RF=../intermediates/rf1
mkdir -p "$S/runs_v3"
sha256sum l3_seam_grade_v3.py > "$S/runs_v3/sha_$TAG.txt"
python l3_seam_grade_v3.py --slug sironia --lem $RF/mountain_lem_20260927_v1_sironia --field $RF/uplift_field_20260927_v1_sironia --part $RF/partition_20260924_v17b_sironia --out "$S/runs_v3/sironia_$TAG" --link-mode hardlink --auto-crops 2 --crop pantal_north:5700:6350:700:900 --crop pantal_south:6900:5500:700:800 --crop enidar_south:4400:5700:450:500 --crop enidar_north:3250:5560:400:500 > "$S/runs_v3/sironia_$TAG.log" 2>&1 &
python l3_seam_grade_v3.py --slug ela_tarem --lem $RF/mountain_lem_20260927_v2_ela_tarem --field $RF/uplift_field_20260927_v2_ela_tarem --part $RF/partition_20260925_v17e_ela_tarem --out "$S/runs_v3/ela_tarem_$TAG" --link-mode hardlink --auto-crops 2 --crop et_canyon_large:1406:2206:260:260 --crop et_island_majoranas:1778:275:200:200 > "$S/runs_v3/ela_tarem_$TAG.log" 2>&1 &
python l3_seam_grade_v3.py --slug lp --lem $RF/mountain_lem_20260927_v2_lp --field $RF/uplift_field_20260927_v2_lp --part $RF/partition_20260924_v17d_lp --out "$S/runs_v3/lp_$TAG" --link-mode hardlink --auto-crops 2 --crop lp_island_vanter:1254:7564:180:180 --crop lp_island_odarset:5431:737:180:180 > "$S/runs_v3/lp_$TAG.log" 2>&1 &
python l3_seam_grade_v3.py --slug kethara --lem $RF/mountain_lem_20260927_v2_kethara --field $RF/uplift_field_20260927_v1_kethara --part $RF/partition_20260924_v17d_kethara --out "$S/runs_v3/kethara_$TAG" --link-mode hardlink --auto-crops 2 --crop ke_island_grandsol:6593:5763:180:180 --crop ke_fjord_upland:1431:3164:180:180 > "$S/runs_v3/kethara_$TAG.log" 2>&1 &
wait
echo "done $TAG"
