#!/usr/bin/env bash
# l03: the collapse on the eleven candidate Stage F surfaces (audit F67 tags), scratch only. usage: bash l03_run_all.sh <A|B> [slugs...]
S="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_L"
cd "C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts" || exit 2
RF="../intermediates/rf1"
RUN="$1"; shift
SLUGS="${*:-ela_tarem lp kethara arisca_ulthwain karas_guran kal_torith alturasia kal_ushar maris sironia polnaria}"
mkdir -p "$S/runs/$RUN"
for slug in $SLUGS; do
  case "$slug" in
    ela_tarem)       TAG=20260929_r1; PART=partition_20260925_v17e_ela_tarem;       FLD=uplift_field_20260927_v2_ela_tarem;;
    lp)              TAG=20260929_r1; PART=partition_20260924_v17d_lp;              FLD=uplift_field_20260927_v2_lp;;
    kethara)         TAG=20260929_r1; PART=partition_20260924_v17d_kethara;         FLD=uplift_field_20260927_v1_kethara;;
    arisca_ulthwain) TAG=20260929_r1; PART=partition_20260924_v17d_arisca_ulthwain; FLD=uplift_field_20260927_v1_arisca_ulthwain;;
    sironia)         TAG=20260929_r1; PART=partition_20260924_v17b_sironia;         FLD=uplift_field_20260927_v1_sironia;;
    kal_torith)      TAG=20260929_r1; PART=partition_20260924_v17d_kal_torith;      FLD=uplift_field_20260927_v1_kal_torith;;
    alturasia)       TAG=20260929_v1; PART=partition_20260924_v17d_alturasia;       FLD=uplift_field_20260929_v1_alturasia;;
    karas_guran)     TAG=20260929_v1; PART=partition_20260924_v17d_karas_guran;     FLD=uplift_field_20260929_v1_karas_guran;;
    kal_ushar)       TAG=20260929_v1; PART=partition_20260925_v17e_kal_ushar;       FLD=uplift_field_20260929_v1_kal_ushar;;
    polnaria)        TAG=20260929_v1; PART=partition_20260925_v17e_polnaria;        FLD=uplift_field_20260929_v1_polnaria;;
    maris)           TAG=20260929_v1; PART=partition_20260924_v17d_maris;           FLD=uplift_field_20260927_v1_maris;;
  esac
  OUT="$S/runs/$RUN/collapse_$slug"
  [ -d "$OUT" ] && { echo "== $slug: exists, skipped"; continue; }
  echo "== START $slug $(date +%H:%M:%S) free $(wmic OS get FreePhysicalMemory | tr -d '\r' | sed -n 2p | tr -d ' ') kB"
  python l3_sea_cliff_collapse_v1.py --slug $slug --heights "$RF/heights_v17_${TAG}_$slug/${slug}_elev_v17.npy" --partition $PART \
    --field "$RF/$FLD" --out "$OUT" > "$S/runs/$RUN/log_$slug.txt" 2>&1
  echo "== END $slug exit $? $(date +%H:%M:%S)"
  tail -1 "$S/runs/$RUN/log_$slug.txt" | cut -c1-600
done
