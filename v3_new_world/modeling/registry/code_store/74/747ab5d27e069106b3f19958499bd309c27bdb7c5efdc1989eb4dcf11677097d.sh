#!/usr/bin/env bash
# agent C (S12, 2026-09-26, third task): Stage C v17 on LP, UNTRACKED, into the scratch folder: chain Q2's arguments with
# the given fjord-regions dir and regions file, --region-env-sigma-km 60 (R102-1).
#   run_stageC_v17_lp.sh <fjord regions dir> <regions json> <outname>
SC="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
AC="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_C"
cd "$SC"
RF="../intermediates/rf1"
ARGS=(--slug lp --part $RF/partition_20260924_v17d_lp --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1
      --fjord-regions "$1" --lone-uplands --island-uplands --release-upland-passes --lc-sigma-km 45 --lc-k 3.0
      --regions "$2" --region-env-sigma-km 60)
echo "== START stageC_v17_lp $3 $(date +%H:%M:%S)"
echo "python -u l3_uplift_field_v17.py ${ARGS[*]} --out $AC/$3"
python -u l3_uplift_field_v17.py "${ARGS[@]}" --out "$AC/$3"
echo "== END exit $? $(date +%H:%M:%S)"
