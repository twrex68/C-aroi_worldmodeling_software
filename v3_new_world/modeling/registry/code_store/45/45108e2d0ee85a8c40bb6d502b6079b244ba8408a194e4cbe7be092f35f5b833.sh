#!/usr/bin/env bash
# agent_G2: an UNTRACKED scratch window run of the Stage D driver with the rollout's flags (Kal Torith or Ela Tarem).
#   run_win.sh <driver.py> <slug> <tag> <Y0> <X0> <H> <W> [extra flags ...]
# out  = agent_G2/runs/<tag>, work = agent_G2/work/<tag> (fresh; refused if it exists), log = agent_G2/logs/<tag>.log
set -u
G2="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_G2"
SCRIPTS="/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
DRV="$1"; SLUG="$2"; TAG="$3"; Y0="$4"; X0="$5"; HH="$6"; WW="$7"; shift 7
OUT="$G2/runs/$TAG"; WORK="$G2/work/$TAG"; LOG="$G2/logs/$TAG.log"
mkdir -p "$G2/runs" "$G2/work" "$G2/logs"
if [ -e "$OUT" ]; then echo "REFUSED: $OUT exists"; exit 2; fi
if [ -e "$WORK" ] && [ "${REUSE_WORK:-0}" != "1" ]; then echo "REFUSED: $WORK exists"; exit 2; fi
case "$SLUG" in
  kal_torith) FIELD="../intermediates/rf1/uplift_field_20260927_v1_kal_torith"; FJ=(--fjord-detail --fjord-detail-set "rel=24:0;kvar=0;peakfit=1;t=50");;
  ela_tarem) FIELD="../intermediates/rf1/uplift_field_20260927_v2_ela_tarem"; FJ=();;
  *) echo "unknown slug"; exit 2;;
esac
WIN=()
if [ "$Y0" != "full" ]; then WIN=(--window "$Y0" "$X0" "$HH" "$WW"); fi
cd "$SCRIPTS" || exit 2
PY=(python "$DRV")
if [ "${DEV:-0}" = "1" ]; then PY=(python "$G2/run_dev.py" "$DRV"); fi
echo "START $(date '+%F %T') ${PY[*]} $SLUG $TAG ${WIN[*]} $* (workers ${WORKERS:-4})" > "$LOG"
"${PY[@]}" --slug "$SLUG" --field "$FIELD" --out "$OUT" --work "$WORK" "${WIN[@]}" --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 \
  --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers "${WORKERS:-4}" --upland-steps 300 --family-rough --family-rough-v 2 --upl-t 2:25,3:12 \
  --plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence --upland-u-headroom --upland-peak-fit --pass-ramp \
  --region-kinds ../intermediates/rf1/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json \
  --region-kind-set "hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35" \
  "${FJ[@]}" --tag "$TAG" "$@" >> "$LOG" 2>&1
RC=$?
echo "END $(date '+%F %T') rc=$RC" >> "$LOG"
exit $RC
