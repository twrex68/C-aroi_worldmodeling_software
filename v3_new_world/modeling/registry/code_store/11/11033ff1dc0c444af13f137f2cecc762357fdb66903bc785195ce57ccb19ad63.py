"""Agent K: the SCRATCH HARNESS for the Stage H post-D chain (untracked). It runs a producer's EXACT source text as if it were
installed (compiled under its install path, so its PROJECT / RF / sys.path come out right), and emulates the DATA
generations the tracked chain writes under rf1 -- which an agent may not write -- by pointing three things at scratch:
  * the refit record of the slug (c1_world_island_transform_v1's candidate_transform.json): cearoi_s12_sheet_geom_v1.REFIT,
    cearoi_s12_sheet_geom_v2.REFIT and render_phys.RF read the scratch mirror (K50_RF_MIRROR, holding
    c1/refit_drymatched_20260918/<slug>/);
  * the slug-keyed L8 folder rf1/l8_routing_20260924_v16_p2d_<slug> (c1_world_island_l8_v1): numpy.load of a path inside it
    is answered from K50_L8 (the same file name);
  * the districts generation v11 (l3_world_island_districts_v1): cearoi_districts_loader_v2.GENERATIONS["v11"] = K50_V11.
New modules not yet installed (the post-D versions in K50_NEW: the loader v2, ...) are loaded from K50_NEW under their
install path. Nothing else is touched; every other read is the real rf1.
    python k50_run.py <source .py> <install path relative to scripts/> [producer args...]"""
import importlib.util
import os
import runpy  # noqa: F401  (documentation: the run is an exec of the source under its install path, as runpy does)
import sys
from pathlib import Path

PROJECT = Path(os.environ.get("CEAROI_PROJECT", r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"))
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
src, inst = Path(sys.argv[1]), sys.argv[2]
args = sys.argv[3:]
NEW = Path(os.environ["K50_NEW"]) if os.environ.get("K50_NEW") else None
MIRROR = Path(os.environ["K50_RF_MIRROR"]) if os.environ.get("K50_RF_MIRROR") else None
L8 = Path(os.environ["K50_L8"]) if os.environ.get("K50_L8") else None
V11 = Path(os.environ["K50_V11"]) if os.environ.get("K50_V11") else None
SLUG = os.environ.get("K50_SLUG", "farhold_group")
sys.path.insert(0, str(SCRIPTS))


def load_as_installed(name, source, install_path):
    spec = importlib.util.spec_from_loader(name, loader=None, origin=str(install_path))
    mod = importlib.util.module_from_spec(spec)
    mod.__file__ = str(install_path)
    sys.modules[name] = mod
    code = compile(Path(source).read_text(encoding="utf-8"), str(install_path), "exec")
    exec(code, mod.__dict__)
    return mod


# the not-yet-installed modules, under their install paths
if NEW is not None and (NEW / "cearoi_districts_loader_v2.py").exists():
    L2 = load_as_installed("cearoi_districts_loader_v2", NEW / "cearoi_districts_loader_v2.py", SCRIPTS / "cearoi_districts_loader_v2.py")
    if V11 is not None:
        L2.GENERATIONS["v11"] = V11
# the geometry data generation (the slug's refit record)
if MIRROR is not None:
    import cearoi_s12_sheet_geom_v1 as V1
    import cearoi_s12_sheet_geom_v2 as V2
    refit = MIRROR / "c1/refit_drymatched_20260918"
    V1.REFIT = refit
    V2.REFIT = refit
    sys.path.insert(1, str(SCRIPTS / "_s12_patchers/scratch_2026-09-25"))
    import render_phys
    render_phys.RF = MIRROR
# the slug-keyed L8 folder
if L8 is not None:
    import numpy as np
    _load = np.load
    key = f"l8_routing_20260924_v16_p2d_{SLUG}"

    def load_remap(file, *a, **k):
        p = str(file)
        if key in p.replace("\\", "/"):
            file = L8 / Path(p).name
        return _load(file, *a, **k)
    np.load = load_remap
target = SCRIPTS / inst
# numba's on-disk cache for the producer's OWN kernels: the scratch path exceeds Windows' 260-character limit for the cache
# files, so the target's njit(cache=True) compiles in memory instead (the same machine code; already-imported modules keep
# their caches)
try:
    import numba
    _njit = numba.njit

    def _njit_nocache(*a, **k):
        k.pop("cache", None)
        return _njit(*a, **k)
    numba.njit = _njit_nocache
except ImportError:
    pass
sys.argv = [str(target)] + args
glb = {"__name__": "__main__", "__file__": str(target), "__builtins__": __builtins__}
# the code object carries the REAL source path (numba's cache=True locates functions by co_filename); __file__ is the install
# path, so the producer's PROJECT / RF / sys.path come out as installed
code = compile(src.read_text(encoding="utf-8"), str(src.resolve()), "exec")
exec(code, glb)
