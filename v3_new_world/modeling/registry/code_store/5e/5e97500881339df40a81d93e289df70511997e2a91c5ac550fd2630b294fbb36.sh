#!/usr/bin/env bash
# Agent K: null runs of the post-D versions against TRACKED records of a continent sheet (Alturasia, the 20261001_c1 collapse
# refit): plates_sheet_build_v5 (no --h13) vs plates_v17_20261001_c1_alturasia (v4), hill_cap_check_v5 vs
# hill_cap_check_v4_20261001_c1_alturasia (v4) -- the same command lines, outputs to scratch, compared file by file.
# (The plates are not published: --no-publish; v4's run published, which does not change its output folder.)
set -u
K="$(cd "$(dirname "$0")" && pwd)"
P="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding"
S="$P/v3_new_world/modeling/scripts"
RF="$P/v3_new_world/modeling/intermediates/rf1"
O="$K/stageH_v4/null_alturasia"; mkdir -p "$O"
export CEAROI_PROJECT="$P"
unset K50_RF_MIRROR K50_L8 K50_V11
export K50_NEW="$K/install/post_d"
cd "$S"
echo "== plates v5 $(date +%H:%M:%S)"
python "$K/k50_run.py" "$K/install/post_d/plates_sheet_build_v5.py" plates_sheet_build_v5.py --slug alturasia --v17 ../intermediates/rf1/heights_v17_20260929_v1_alturasia \
  --lem ../intermediates/rf1/seam_grade_20260929_v1_alturasia --glacial ../intermediates/rf1/glacial_20260929_v1_alturasia --field ../intermediates/rf1/uplift_field_20260929_v1_alturasia \
  --heights ../intermediates/rf1/drainage_integrity_20261001_c1_alturasia/alturasia_elev_integrity.npy --pub-dir S12_rollout_v3 --no-publish --out "$O/plates_v5" > "$O/plates_v5.log" 2>&1
echo "   exit $?"
echo "== hill cap v5 $(date +%H:%M:%S)"
python "$K/k50_run.py" "$K/install/post_d/hill_cap_check_v5.py" _s12_patchers/scratch_2026-09-26/hill_cap_check_v5.py --slug alturasia --field ../intermediates/rf1/uplift_field_20260929_v1_alturasia \
  --partition partition_20260924_v17d_alturasia --lem ../intermediates/rf1/seam_grade_20260929_v1_alturasia --integrity ../intermediates/rf1/drainage_integrity_20261001_c1_alturasia \
  --out "$O/hill_cap_v5" > "$O/hill_cap_v5.log" 2>&1
echo "   exit $?"
for f in alturasia_v17_overview.png alturasia_v17_profiles.png alturasia_v17_sites_1.png; do cmp -s "$RF/plates_v17_20261001_c1_alturasia/$f" "$O/plates_v5/$f" && echo "plates $f identical" || echo "plates $f DIFFERS"; done
for f in hill_cap_alturasia.png hill_cap_check.json; do cmp -s "$RF/hill_cap_check_v4_20261001_c1_alturasia/$f" "$O/hill_cap_v5/$f" && echo "hill cap $f identical" || echo "hill cap $f DIFFERS"; done
