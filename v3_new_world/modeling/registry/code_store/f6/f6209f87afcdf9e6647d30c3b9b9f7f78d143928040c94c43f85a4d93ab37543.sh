#!/usr/bin/env bash
# Agent K (v4): the null run of l3_drainage_integrity_v5 (no --h13) against the TRACKED v4 record of Ela Tarem
# (drainage_integrity_20261001_c2_ela_tarem, v4 sha256 b7e10de1...): the same command line, output to scratch, every array
# compared byte for byte (integrity.json differs by its run-specific fields only). Waits while free memory < 15 GB.
set -u
K="$(cd "$(dirname "$0")" && pwd)"
P="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding"
S="$P/v3_new_world/modeling/scripts"
RF="$P/v3_new_world/modeling/intermediates/rf1"
O="$K/stageH_v4/null_et"; mkdir -p "$O"
export CEAROI_PROJECT="$P"
unset K50_RF_MIRROR K50_L8 K50_V11
export K50_NEW="$K/install/post_d"
while :; do
  FREE=$(powershell -NoProfile -Command "[math]::Floor((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)"); FREE=${FREE//[$'\r\n ']/}
  [ "${FREE:-0}" -ge 15 ] && break
  echo "   free memory ${FREE} GB < 15 GB: waiting 60 s $(date +%H:%M:%S)"; sleep 60
done
cd "$S"
echo "== integrity v5 null (ET c2) $(date +%H:%M:%S)"
python "$K/k50_run.py" "$K/install/post_d/l3_drainage_integrity_v5.py" l3_drainage_integrity_v5.py --slug ela_tarem \
  --heights ../intermediates/rf1/sea_cliff_collapse_20261001_c2_ela_tarem/ela_tarem_elev_collapsed.npy --partition partition_20260925_v17e_ela_tarem \
  --field ../intermediates/rf1/uplift_field_20260927_v2_ela_tarem --out "$O/integrity_v5" > "$O/integrity_v5.log" 2>&1
echo "   exit $?"
for f in ela_tarem_elev_integrity.npy ela_tarem_integrity_basins.npy ela_tarem_integrity_cut.npy ela_tarem_integrity_fill.npy ela_tarem_integrity_sinks.npy ela_tarem_integrity_plate.png; do
  cmp -s "$RF/drainage_integrity_20261001_c2_ela_tarem/$f" "$O/integrity_v5/$f" && echo "integrity $f identical" || echo "integrity $f DIFFERS"
done
