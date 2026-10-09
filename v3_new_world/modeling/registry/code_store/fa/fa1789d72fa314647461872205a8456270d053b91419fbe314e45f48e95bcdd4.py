"""Run a project script using explicitly installed project-local dependencies."""
from pathlib import Path
import runpy
import sys

packages = Path(__file__).resolve().parents[2] / ".python-packages"
if not packages.is_dir():
    raise SystemExit(f"Project dependencies are missing: {packages}")
sys.path.insert(0, str(packages))
if len(sys.argv) < 2:
    raise SystemExit("Usage: python project_python.py SCRIPT [ARGUMENTS ...]")
script = Path(sys.argv[1]).resolve()
sys.argv = [str(script), *sys.argv[2:]]
sys.path.insert(0, str(script.parent))
runpy.run_path(str(script), run_name="__main__")
