#!/usr/bin/env bash
# agent_I scratch: one untracked l3_seam_grade_v2 run -> runs_v3/<slug>_<tag>
# usage: bash run_one_v2.sh <slug> <tag> [extra args...]
SLUG="${1:?slug}"; TAG="${2:?tag}"; shift 2
S="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_I"
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts" || exit 1
RF=../intermediates/rf1
mkdir -p "$S/runs_v3"
case "$SLUG" in
  sironia) IN="--lem $RF/mountain_lem_20260927_v1_sironia --field $RF/uplift_field_20260927_v1_sironia --part $RF/partition_20260924_v17b_sironia --crop pantal_north:5700:6350:700:900 --crop pantal_south:6900:5500:700:800 --crop enidar_south:4400:5700:450:500 --crop enidar_north:3250:5560:400:500" ;;
  ela_tarem) IN="--lem $RF/mountain_lem_20260927_v2_ela_tarem --field $RF/uplift_field_20260927_v2_ela_tarem --part $RF/partition_20260925_v17e_ela_tarem --crop et_canyon_large:1406:2206:260:260 --crop et_island_majoranas:1778:275:200:200" ;;
  lp) IN="--lem $RF/mountain_lem_20260927_v2_lp --field $RF/uplift_field_20260927_v2_lp --part $RF/partition_20260924_v17d_lp --crop lp_island_vanter:1254:7564:180:180 --crop lp_island_odarset:5431:737:180:180" ;;
  kethara) IN="--lem $RF/mountain_lem_20260927_v2_kethara --field $RF/uplift_field_20260927_v1_kethara --part $RF/partition_20260924_v17d_kethara --crop ke_island_grandsol:6593:5763:180:180 --crop ke_fjord_upland:1431:3164:180:180" ;;
  *) echo "unknown slug"; exit 2 ;;
esac
sha256sum l3_seam_grade_v3.py > "$S/runs_v3/sha_${SLUG}_$TAG.txt"
python l3_seam_grade_v3.py --slug "$SLUG" $IN --out "$S/runs_v3/${SLUG}_$TAG" --link-mode hardlink --auto-crops 2 "$@" > "$S/runs_v3/${SLUG}_$TAG.log" 2>&1
echo "done ${SLUG}_$TAG rc=$?"
