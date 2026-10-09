"""agent_J: replay a TRACKED generation's exact command with a new producer version into a scratch folder (untracked), then
compare the outputs with the tracked generation (cmp_gen.py).

usage: python replay.py <tracked generation under rf1> <new producer (path relative to scripts)> <scratch out name> [--no-publish]
"""
import json
import subprocess
import sys
import time
from pathlib import Path

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
RF = S.parent / "intermediates/rf1"
J = Path(__file__).resolve().parent
gen, prod, name = sys.argv[1], sys.argv[2], sys.argv[3]
extra = sys.argv[4:]
prov = json.loads((RF / gen / "PROVENANCE.json").read_text(encoding="utf-8"))
cmd = list(prov["run"]["command"])
assert cmd[0].endswith(".py"), cmd[0]
old_prod = Path(cmd[0]).name
args = cmd[1:]
i = args.index("--out")
out = J / "runs" / name
assert not out.exists(), f"{out} exists"
args[i + 1] = str(out)
full = [sys.executable, prod] + args + extra
(J / "runs").mkdir(exist_ok=True)
log = J / "runs" / f"{name}.log"
t0 = time.time()
print(f"replay {gen}: {old_prod} -> {prod}; out {out}", flush=True)
with open(log, "w", encoding="utf-8") as fh:
    fh.write("COMMAND: " + " ".join(full) + "\n")
    fh.flush()
    rc = subprocess.run(full, cwd=S, stdout=fh, stderr=subprocess.STDOUT).returncode
print(f"  exit {rc} in {time.time() - t0:.0f} s (log {log.name})", flush=True)
if rc == 0:
    rc2 = subprocess.run([sys.executable, str(J / "cmp_gen.py"), str(RF / gen), str(out)]).returncode
    print(f"  compare exit {rc2}", flush=True)
sys.exit(rc)
