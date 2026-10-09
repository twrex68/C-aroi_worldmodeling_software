#!/usr/bin/env bash
# Agent K (v4): the null runs of l3_glacial_v4 and l3_plains_stage_v8 (no --h13 / --h14: the loader v2 import is the only other
# change) against the TRACKED v3 / v7 records of Polnaria (glacial_20260929_v1_polnaria, heights_v17_20260929_v1_polnaria; the
# only tracked runs of those versions): the same command lines, outputs to scratch, compared byte for byte. One at a time;
# waits while free memory < 15 GB.
set -u
K="$(cd "$(dirname "$0")" && pwd)"
P="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding"
S="$P/v3_new_world/modeling/scripts"
RF="$P/v3_new_world/modeling/intermediates/rf1"
O="$K/stageH_v4/null_po"; mkdir -p "$O"
export CEAROI_PROJECT="$P"
unset K50_RF_MIRROR K50_L8 K50_V11
export K50_NEW="$K/install/post_d"
waitmem() { while :; do FREE=$(powershell -NoProfile -Command "[math]::Floor((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)"); FREE=${FREE//[$'\r\n ']/}; [ "${FREE:-0}" -ge 15 ] && break; echo "   free ${FREE} GB < 15: waiting 60 s"; sleep 60; done; }
cd "$S"
waitmem; echo "== glacial v4 null (Polnaria) $(date +%H:%M:%S)"
python "$K/k50_run.py" "$K/install/post_d/l3_glacial_v4.py" l3_glacial_v4.py --slug polnaria --field ../intermediates/rf1/uplift_field_20260929_v1_polnaria \
  --lem ../intermediates/rf1/seam_grade_20260929_v1_polnaria --out "$O/glacial_v4" --fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5 > "$O/glacial_v4.log" 2>&1
echo "   exit $?"
for f in polnaria_glacial.npy polnaria_glacial_touched.npy polnaria_glacial_plate.png trough_lake_candidates.json; do
  cmp -s "$RF/glacial_20260929_v1_polnaria/$f" "$O/glacial_v4/$f" && echo "glacial $f identical" || echo "glacial $f DIFFERS"; done
waitmem; echo "== plains v8 null (Polnaria) $(date +%H:%M:%S)"
python "$K/k50_run.py" "$K/install/post_d/l3_plains_stage_v8.py" l3_plains_stage_v8.py --slug polnaria --field ../intermediates/rf1/uplift_field_20260929_v1_polnaria \
  --lem ../intermediates/rf1/seam_grade_20260929_v1_polnaria --glacial ../intermediates/rf1/glacial_20260929_v1_polnaria --out "$O/plains_v8" \
  --plains-variety --super-rivers 1 --cliff-island 0.20 > "$O/plains_v8.log" 2>&1
echo "   exit $?"
for f in polnaria_elev_v17.npy polnaria_lake_bed.npy polnaria_v17_sheet_plate.png; do
  cmp -s "$RF/heights_v17_20260929_v1_polnaria/$f" "$O/plains_v8/$f" && echo "plains $f identical" || echo "plains $f DIFFERS"; done
echo "== done $(date +%H:%M:%S)"
