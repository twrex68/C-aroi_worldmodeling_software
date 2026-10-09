#!/usr/bin/env bash
# Agent M: run a list of scratch Stage C jobs one at a time (memory checked before each; waits while < 15 GB free).
# usage: seq_stageC.sh <jobfile>; each line: <producer.py> <slug> <inventory> <outname> [extra args...]
S="/c/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_M"
while IFS= read -r line; do
  line="${line%$'\r'}"; [ -z "$line" ] && continue; [[ "$line" == \#* ]] && continue
  set -- $line
  prod="$1"; slug="$2"; inv="$3"; name="$4"; shift 4
  [ -d "$S/stageC/$name" ] && { echo "skip $name (exists)"; continue; }
  while :; do
    free=$(wmic OS get FreePhysicalMemory | tr -dc '0-9\n' | grep -v '^$' | head -1)
    [ "${free:-0}" -ge 15000000 ] && break
    echo "$(date +%H:%M:%S) waiting: free ${free} kB"; sleep 60
  done
  echo "$(date +%H:%M:%S) START $name (free ${free} kB)"
  bash "$S/run_stageC.sh" "$prod" "$slug" "$inv" "$S/stageC/$name" "$@" > "$S/logs/stageC_$name.log" 2>&1
  echo "$(date +%H:%M:%S) END $name exit $? $(tail -1 "$S/logs/stageC_$name.log")"
done < "$1"
