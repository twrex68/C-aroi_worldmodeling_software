#!/usr/bin/env bash
# Agent K (v5): THE NULL PROOF of l3_glacial_v5 on the ELEVEN sheets -- v5 without its three opt-in flags, on the exact command
# line of each sheet's latest TRACKED Stage E generation (glacial_20260929_*: glacial v2 on ten sheets, v3 on Polnaria; v3 == v2
# on the ten sheets by v3's own proof, v4 == v3 by the loader v2 null), outputs to scratch, compared byte for byte (the heights,
# the touched mask, the plate, the trough-lake candidates). One sheet at a time; waits while free memory < 15 GB.
set -u
K="$(cd "$(dirname "$0")" && pwd)"
P="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding"
S="$P/v3_new_world/modeling/scripts"
RF="$P/v3_new_world/modeling/intermediates/rf1"
O="$K/stageH_v4/null_g5"; mkdir -p "$O"
export CEAROI_PROJECT="$P"
unset K50_RF_MIRROR K50_L8 K50_V11
export K50_NEW="$K/install/post_d"
cd "$S"
for row in "alturasia 20260929_v1 uplift_field_20260929_v1_alturasia seam_grade_20260929_v1_alturasia" \
           "arisca_ulthwain 20260929_r1 uplift_field_20260927_v1_arisca_ulthwain seam_grade_20260929_r1_arisca_ulthwain" \
           "ela_tarem 20260929_r1 uplift_field_20260927_v2_ela_tarem seam_grade_20260929_r1_ela_tarem" \
           "kal_torith 20260929_r1 uplift_field_20260927_v1_kal_torith seam_grade_20260929_r1_kal_torith" \
           "kal_ushar 20260929_v1 uplift_field_20260929_v1_kal_ushar seam_grade_20260929_v1_kal_ushar" \
           "karas_guran 20260929_v1 uplift_field_20260929_v1_karas_guran seam_grade_20260929_v1_karas_guran" \
           "kethara 20260929_r1 uplift_field_20260927_v1_kethara seam_grade_20260929_r1_kethara" \
           "lp 20260929_r1 uplift_field_20260927_v2_lp seam_grade_20260929_r1_lp" \
           "maris 20260929_v1 uplift_field_20260927_v1_maris seam_grade_20260929_v1_maris" \
           "polnaria 20260929_v1 uplift_field_20260929_v1_polnaria seam_grade_20260929_v1_polnaria" \
           "sironia 20260929_r1 uplift_field_20260927_v1_sironia seam_grade_20260929_r1_sironia"; do
  set -- $row
  slug=$1; tag=$2; fld=$3; sg=$4
  while :; do FREE=$(powershell -NoProfile -Command "[math]::Floor((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)"); FREE=${FREE//[$'\r\n ']/}; [ "${FREE:-0}" -ge 15 ] && break; echo "   free ${FREE} GB < 15: waiting 60 s"; sleep 60; done
  [ -d "$O/$slug" ] || python "$K/k50_run.py" "$K/install/post_d/l3_glacial_v5.py" l3_glacial_v5.py --slug $slug --field "../intermediates/rf1/$fld" --lem "../intermediates/rf1/$sg" \
      --out "$O/$slug" --fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5 > "$O/$slug.log" 2>&1
  res=""
  for f in ${slug}_glacial.npy ${slug}_glacial_touched.npy ${slug}_glacial_plate.png trough_lake_candidates.json; do
    cmp -s "$RF/glacial_${tag}_$slug/$f" "$O/$slug/$f" && res="$res ok" || res="$res DIFF:$f"
  done
  echo "$slug $(date +%H:%M:%S):$res"
done
echo "== GLACIAL v5 NULL DONE $(date +%H:%M:%S)"
