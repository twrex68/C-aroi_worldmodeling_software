#!/usr/bin/env bash
# Agent M scratch Stage D runner: the chain v4 Stage D command (c1_s12_rollout_v4.sh) for one sheet, untracked, --workers 4.
# usage: run_stageD.sh <driver.py> <slug> <field dir> <out dir> <work dir (the sheet's tile folder)> <tag> [extra args...]
set -u
DRV="$1"; slug="$2"; FLD="$3"; OUT="$4"; WORK="$5"; TAG="$6"; shift 6
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts" || exit 9
RF="../intermediates/rf1"
REGIONS="$RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json"
KIND_SET="hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35"
HH="margin=150;sloc=30"
SCARG=(); FJD=()
case "$slug" in
  karas_guran) ;;
  kethara)     FJD=(--fjord-detail --fjord-detail-set "rel=24:0;kvar=0;peakfit=1;t=50");;
  kal_torith)  SCARG=(--small-cell-case "split=pos;lo=4;rtex=1.0;acc=6"); FJD=(--fjord-detail --fjord-detail-set "rel=24:0;kvar=0;peakfit=1;t=50");;
  *) echo "unknown slug"; exit 2;;
esac
echo "== $(date +%H:%M:%S) $DRV $slug field=$FLD out=$OUT work=$WORK extra=$*"
start=$(date +%s)
python "$DRV" --slug $slug --field "$FLD" --out "$OUT" --work "$WORK" --iso-mode fine \
  --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 4 --upland-steps 300 \
  --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence \
  --upland-u-headroom --upland-peak-fit --pass-ramp --region-kinds "$REGIONS" --region-kind-set "$KIND_SET" --hill-headroom "$HH" \
  "${SCARG[@]}" "${FJD[@]}" --tag "$TAG" "$@"
rc=$?
echo "== $(date +%H:%M:%S) exit $rc seconds $(( $(date +%s) - start ))"
exit $rc
