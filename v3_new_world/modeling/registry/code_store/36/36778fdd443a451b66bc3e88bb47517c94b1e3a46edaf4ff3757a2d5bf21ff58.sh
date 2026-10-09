#!/usr/bin/env bash
# Agent M scratch Stage C runner: the chain v4 Stage C command (c1_s12_rollout_v4.sh) for one sheet, untracked, to scratch.
# usage: run_stageC.sh <producer.py> <slug> <inventory.json> <out dir> [extra args...]
set -u
PROD="$1"; slug="$2"; INV="$3"; OUT="$4"; shift 4
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts" || exit 9
RF="../intermediates/rf1"
REGIONS="$RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json"
case "$slug" in
  karas_guran) PART=partition_20260924_v17d_karas_guran; FRARG="";;
  kethara)     PART=partition_20260924_v17d_kethara;     FRARG="--fjord-regions $RF/fjord_regions_20260927_v1_kethara";;
  kal_torith)  PART=partition_20260924_v17d_kal_torith;  FRARG="--fjord-regions $RF/fjord_regions_20260927_v1_kal_torith";;
  *) echo "unknown slug"; exit 2;;
esac
echo "== $(date +%H:%M:%S) $PROD $slug inv=$INV out=$OUT extra=$*"
start=$(date +%s)
python "$PROD" --slug $slug --part $RF/$PART --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1 $FRARG \
  --lone-uplands --island-uplands --release-upland-passes --lc-sigma-km 45 --lc-k 3.0 --regions $REGIONS --region-env-sigma-km 60 \
  --island-contract "$INV" --island-contract-lake-islands --island-contract-keep-fjord --island-contract-plain-share 0.225 \
  --island-contract-region-taper "$@" --out "$OUT"
rc=$?
echo "== $(date +%H:%M:%S) exit $rc seconds $(( $(date +%s) - start ))"
exit $rc
