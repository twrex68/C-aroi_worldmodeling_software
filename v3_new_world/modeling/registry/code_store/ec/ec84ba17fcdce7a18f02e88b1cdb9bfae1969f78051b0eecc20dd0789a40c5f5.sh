#!/usr/bin/env bash
# agent C (S12, 2026-09-26): Stage C v16 runs on Ela Tarem, UNTRACKED, into the scratch folder.
#   run_stageC.sh null     -> the null path: chain P2's exact Stage C v15 arguments (c1_s12_chain_p2_v1.sh), no --regions
#   run_stageC.sh regions  -> the same + --regions <bindings> (the local lone-and-hill envelope)
#   run_stageC.sh regenv   -> the same + --regions <bindings> --region-env-sigma-km 60 (the regional-envelope option)
SC="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
AC="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_C"
cd "$SC"
RF="../intermediates/rf1"
slug=ela_tarem
PART=partition_20260925_v17e_ela_tarem
ARGS=(--slug $slug --part $RF/$PART --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1
      --ranges $RF/ranges_20260925_v4_$slug --extra $RF/$PART/promotion.json --lone-uplands --island-uplands --release-upland-passes
      --canyons large,medium --canyon-apron 0.3 --lc-sigma-km 45 --lc-k 3.0)
case "$1" in
  null)    OUT="$AC/$2"; EXTRA=() ;;
  regions) OUT="$AC/$2"; EXTRA=(--regions "$AC/rough_region_bindings_et_v1.json") ;;
  regenv)  OUT="$AC/$2"; EXTRA=(--regions "$AC/rough_region_bindings_et_v1.json" --region-env-sigma-km 60) ;;
  *) echo "usage: $0 null|regions|regenv <outname>"; exit 2 ;;
esac
echo "== START $1 $(date +%H:%M:%S)"
echo "python -u l3_uplift_field_v16.py ${ARGS[*]} ${EXTRA[*]} --out $OUT"
python -u l3_uplift_field_v16.py "${ARGS[@]}" "${EXTRA[@]}" --out "$OUT"
echo "== END exit $? $(date +%H:%M:%S)"
