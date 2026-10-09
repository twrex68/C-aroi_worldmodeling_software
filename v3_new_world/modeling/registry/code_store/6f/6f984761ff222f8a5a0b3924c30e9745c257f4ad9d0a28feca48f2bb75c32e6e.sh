#!/usr/bin/env bash
# Agent K (v4, R111): one Stage D WINDOW on the farhold_group frame (untracked) with the INSTALLED driver v36
# (scripts/l3_mountain_lem_v36.py), Stage H chain v1/v2's Stage D flags verbatim except --workers 3 (main + 3 = 4 processes;
# the two R111 windows of 11:42 / 11:47 ran with --workers 4, i.e. 5 processes for 75 s each -- a slip, recorded) and the window.
# Waits while free memory < 15 GB.
#   bash k55_window.sh <field dir> <out dir> <y0> <x0> <h> <w> <tag> [extra driver args...]
set -u
FLD="$1"; OUTD="$2"; Y0="$3"; X0="$4"; WH="$5"; WW="$6"; TAG="$7"; shift 7
P="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding"
S="$P/v3_new_world/modeling/scripts"
RF="$P/v3_new_world/modeling/intermediates/rf1"
REGIONS="$RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json"
KIND_SET="hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35"
while :; do
  FREE=$(powershell -NoProfile -Command "[math]::Floor((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)")
  FREE=${FREE//[$'\r\n ']/}
  [ "${FREE:-0}" -ge 15 ] && break
  echo "   free memory ${FREE} GB < 15 GB: waiting 60 s $(date +%H:%M:%S)"; sleep 60
done
echo "== window $TAG ($Y0 $X0 $WH $WW) free ${FREE} GB $(date +%H:%M:%S)"
cd "$S"
CEAROI_PROJECT="$P" python l3_mountain_lem_v36.py --slug farhold_group --field "$FLD" --out "$OUTD" --work "${OUTD}_work" --iso-mode fine \
   --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 3 --upland-steps 300 \
   --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence \
   --upland-u-headroom --upland-peak-fit --pass-ramp --region-kinds "$REGIONS" --region-kind-set "$KIND_SET" --hill-headroom "margin=150;sloc=30" \
   --window "$Y0" "$X0" "$WH" "$WW" --tag "stageH_v4_$TAG" "$@" > "${OUTD}.log" 2>&1
echo "   exit $? $(date +%H:%M:%S)"
