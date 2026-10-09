#!/usr/bin/env bash
# agent C (S12, 2026-09-26, second task): Stage C v17 runs (copy of run_stageC_v2.sh with v17), UNTRACKED, into the scratch folder.
#   run_stageC_v2.sh <sheet: et|lp> <mode: null|regions> <outname>
#   et: chain P2's Stage C arguments (c1_s12_chain_p2_v1.sh); lp: chain Q2's Stage C arguments (c1_s12_chain_q2_v1.sh,
#   built there with l3_uplift_field_v14.py; v15/v16's extra options stay at their defaults).
#   regions: + --regions rough_region_bindings_all_v1.json --region-env-sigma-km 60 (R102-1).
SC="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
AC="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_C"
cd "$SC"
RF="../intermediates/rf1"
case "$1" in
  et) PART=partition_20260925_v17e_ela_tarem
      ARGS=(--slug ela_tarem --part $RF/$PART --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1
            --ranges $RF/ranges_20260925_v4_ela_tarem --extra $RF/$PART/promotion.json --lone-uplands --island-uplands --release-upland-passes
            --canyons large,medium --canyon-apron 0.3 --lc-sigma-km 45 --lc-k 3.0) ;;
  lp) PART=partition_20260924_v17d_lp
      ARGS=(--slug lp --part $RF/$PART --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1
            --fjord-regions $RF/fjord_regions_20260926_v1_lp --lone-uplands --island-uplands --release-upland-passes --lc-sigma-km 45 --lc-k 3.0) ;;
  *) echo "usage: $0 et|lp null|regions <out>"; exit 2 ;;
esac
case "$2" in
  null) EXTRA=() ;;
  regions) EXTRA=(--regions "$AC/rough_region_bindings_all_v1.json" --region-env-sigma-km 60) ;;
  *) echo "usage: $0 et|lp null|regions <out>"; exit 2 ;;
esac
OUT="$AC/$3"
echo "== START $1 $2 $(date +%H:%M:%S)"
echo "python -u l3_uplift_field_v17.py ${ARGS[*]} ${EXTRA[*]} --out $OUT"
python -u l3_uplift_field_v17.py "${ARGS[@]}" "${EXTRA[@]}" --out "$OUT"
echo "== END exit $? $(date +%H:%M:%S)"
