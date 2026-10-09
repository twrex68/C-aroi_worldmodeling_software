"""agent_B2 scratch: run the DRAFT v21 (scratch mirror proj/v3_new_world/modeling/scripts, whose intermediates/rf1 is a
junction to the project's rf1) through the Win32 long-path prefix, so its PROJECT = parents[3] resolves to the mirror and
the rf1 paths (> 260 chars) open. Arguments are passed through unchanged. B2_DRV (env) = another driver file name in the
mirror (the constant-sweep copies); default l3_mountain_lem_v21.py."""
import os
import subprocess
import sys

MIR = r"\\?\C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_B2\proj\v3_new_world\modeling\scripts"
DRV = MIR + "\\" + os.environ.get("B2_DRV", "l3_mountain_lem_v21.py")
print("launch", DRV, flush=True)
sys.exit(subprocess.call([sys.executable, DRV] + sys.argv[1:]))
