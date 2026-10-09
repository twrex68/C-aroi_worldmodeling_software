#!/usr/bin/env bash
# Agent K (v5): THE NULL PROOF of l3_seam_grade_v5 -- the only tracked seam v4 run (Polnaria, seam_grade_20260929_v1_polnaria),
# the same command line, output to scratch, every non-JSON file compared byte for byte; the two JSON reports compared without
# the producer / timing keys and v5's added key (by k69b in python). Waits while free memory < 15 GB.
set -u
K="$(cd "$(dirname "$0")" && pwd)"
P="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding"
S="$P/v3_new_world/modeling/scripts"
RF="$P/v3_new_world/modeling/intermediates/rf1"
O="$K/stageH_v4/null_s5"; mkdir -p "$O"
export CEAROI_PROJECT="$P"
unset K50_RF_MIRROR K50_L8 K50_V11
export K50_NEW="$K/install/post_d"
while :; do FREE=$(powershell -NoProfile -Command "[math]::Floor((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)"); FREE=${FREE//[$'\r\n ']/}; [ "${FREE:-0}" -ge 15 ] && break; echo "   free ${FREE} GB < 15: waiting 60 s"; sleep 60; done
cd "$S"
[ -d "$O/polnaria" ] || python "$K/k50_run.py" "$K/install/post_d/l3_seam_grade_v5.py" l3_seam_grade_v5.py --slug polnaria --lem ../intermediates/rf1/mountain_lem_20260929_v1_polnaria \
  --field ../intermediates/rf1/uplift_field_20260929_v1_polnaria --part ../intermediates/rf1/partition_20260925_v17e_polnaria --out "$O/polnaria" \
  --apron-frac 0 --keep-share 0.10 --auto-crops 3 > "$O/polnaria.log" 2>&1
echo "   exit $?"
for f in $(ls "$RF/seam_grade_20260929_v1_polnaria" | grep -v -E '\.json$'); do
  cmp -s "$RF/seam_grade_20260929_v1_polnaria/$f" "$O/polnaria/$f" && echo "seam $f identical" || echo "seam $f DIFFERS"
done
