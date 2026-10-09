"""agent_G2: run a DEV build of the driver (scratch copy) as if it sat in the scripts folder (its PROJECT / RF paths and the
sibling imports resolve there). Use --workers 1 (no process pool: the spawned workers could not import the dev module).
    python run_dev.py <dev driver.py> <driver args ...>"""
import sys
from pathlib import Path

REAL = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
dev = Path(sys.argv[1]).resolve()
sys.argv = [str(REAL / ("dev_" + dev.name))] + sys.argv[2:]
if "--workers" in sys.argv and sys.argv[sys.argv.index("--workers") + 1] != "1":
    raise SystemExit("run_dev: use --workers 1")
sys.path.insert(0, str(REAL))
g = {"__name__": "__main__", "__file__": str(REAL / ("dev_" + dev.name)), "__builtins__": __builtins__}
exec(compile(dev.read_text(encoding="utf-8"), str(dev), "exec"), g)
