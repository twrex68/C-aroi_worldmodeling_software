#!/usr/bin/env bash
# Agent K (v5): layout v3 + field v3 on spec v3 (scratch), then the Stage D windows of every changed island (whole-island
# windows: the island's own tile boundary, as in the full run) with the installed driver v36 (k55_window.sh, --workers 3).
#   bash k67_v5_windows.sh <run tag>
set -u
K="$(cd "$(dirname "$0")" && pwd)"
P="C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding"
S="$P/v3_new_world/modeling/scripts"
RF="$P/v3_new_world/modeling/intermediates/rf1"
R="$K/stageH_v4/v5_$1"; mkdir -p "$R"
export CEAROI_PROJECT="$P"
cd "$S"
[ -d "$R/layout" ] || python "$K/install/l3_world_island_layout_v3.py" --frame "$RF/world_island_frames_20261001_v1/farhold_group/frame.json" \
   --outline "$RF/world_island_outline_20261001_v1_farhold_group" --spec "$K/install/stageH_layout_spec_v3.json" --out "$R/layout" > "$R/layout.log" 2>&1 || exit 1
echo "layout done $(date +%H:%M:%S)"
[ -d "$R/field" ] || python "$K/install/l3_world_island_field_v3.py" --part "$R/layout" --spec "$K/install/stageH_layout_spec_v3.json" --out "$R/field" > "$R/field.log" 2>&1 || exit 1
echo "field done $(date +%H:%M:%S)"
for spec in "w02 2516 86 643 784" "w06 1499 1815 394 372" "w03 1175 234 634 410" "titha 1134 710 1831 1151"; do
  set -- $spec
  [ -d "$R/win_$1" ] || bash "$K/k55_window.sh" "$R/field" "$R/win_$1" $2 $3 $4 $5 "v5_$1"
done
echo "== V5 WINDOWS DONE $(date +%H:%M:%S)"
