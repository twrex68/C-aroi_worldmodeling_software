#!/usr/bin/env bash
# l04: the integrity pass (chain v4's command, l3_drainage_integrity_v4) on the COLLAPSED surfaces of run A, then check v2 on its
# output. Scratch only. usage: bash l04_integrity_followup.sh <run> [slugs...]   (default ela_tarem karas_guran)
S="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_L"
cd "C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts" || exit 2
RF="../intermediates/rf1"
RUN="$1"; shift
SLUGS="${*:-ela_tarem karas_guran}"
for slug in $SLUGS; do
  case "$slug" in
    ela_tarem)   PART=partition_20260925_v17e_ela_tarem;   FLD=uplift_field_20260927_v2_ela_tarem;;
    karas_guran) PART=partition_20260924_v17d_karas_guran; FLD=uplift_field_20260929_v1_karas_guran;;
    lp)          PART=partition_20260924_v17d_lp;          FLD=uplift_field_20260927_v2_lp;;
    kethara)     PART=partition_20260924_v17d_kethara;     FLD=uplift_field_20260927_v1_kethara;;
  esac
  CC="$S/runs/$RUN/collapse_$slug"
  INT="$S/runs/$RUN/integrity_$slug"
  SCC="$S/runs/$RUN/check_v2_$slug"
  echo "== START integrity $slug $(date +%H:%M:%S)"
  [ -d "$INT" ] || python l3_drainage_integrity_v4.py --slug $slug --heights "$CC/${slug}_elev_collapsed.npy" --partition $PART --field "$RF/$FLD" --out "$INT" > "$S/runs/$RUN/log_integrity_$slug.txt" 2>&1
  echo "== END integrity $slug exit $? $(date +%H:%M:%S)"
  [ -d "$SCC" ] || python c1_sea_cliff_check_v2.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --out "$SCC" > "$S/runs/$RUN/log_check_v2_$slug.txt" 2>&1
  echo "== END check v2 $slug exit $? $(date +%H:%M:%S)"
  tail -3 "$S/runs/$RUN/log_check_v2_$slug.txt"
done
