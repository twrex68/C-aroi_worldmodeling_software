#!/usr/bin/env bash
# agent C (S12, 2026-09-26, fourth task): c1_fjord_regions_v3 on LP (copy of run_fjord_v2.sh), UNTRACKED, into the scratch folder.
#   run_fjord_v3.sh null <out>      -> v1's exact arguments (rf1/fjord_regions_20260926_v1_lp/PROVENANCE.json), no --extend
#   run_fjord_v3.sh extend <out>    -> the same + --extend <regions file v2> LP-3 --extend-taper-km 150 (R103-1)
SC="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
AC="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_C"
cd "$SC"
ARGS=(--slug lp --merge-km 800 --close-km 400 --taper-km 150 --wobble-km 90 --axis snap)
case "$1" in
  null) EXTRA=() ;;
  extend) EXTRA=(--extend "$AC/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json" LP-3 --extend-taper-km 150) ;;
  *) echo "usage: $0 null|extend <out>"; exit 2 ;;
esac
echo "== START fjord $1 $(date +%H:%M:%S)"
echo "python -u c1_fjord_regions_v3.py ${ARGS[*]} ${EXTRA[*]} --out $AC/$2"
python -u c1_fjord_regions_v3.py "${ARGS[@]}" "${EXTRA[@]}" --out "$AC/$2"
echo "== END exit $? $(date +%H:%M:%S)"
