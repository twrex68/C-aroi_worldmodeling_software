"""cearoi_provenance_v1.py -- shared provenance library (R73-1, 2026-09-23).

The author: "make sure all of this is being saved as rerunnable code, models, seeds, data,
scripts, etc. Make sure all data we produce for this project is saved and tracked by
generation and what drove its creation in the meta data."

This library is the one place that defines HOW a generation's provenance is recorded, so the
tracked-run wrapper (c1_tracked_run_v1.py), the registry (c1_generation_registry_v1.py) and any
future producer write the same schema.

PROVENANCE SCHEMA  "cearoi-provenance-v1"  (one PROVENANCE.json per generation directory, or
<file>.provenance.json beside a single-file generation):

  schema, generation, created (ISO time), host
  why        : {authority (ruling id(s)), reason (free text), requested_by}
  run        : {command (argv), cwd, return_code, seconds, log}
  code       : {producer {path, sha256}, closure [{module, path, sha256}], code_store}
  inputs     : [{path, sha256, bytes, via ('argv'|'freeze'|'report')}]
  freeze     : {path, sha256} or null
  seeds      : {project_seed, seed_schema, realized ...} as the producer reported them
  parameters : argv options parsed as key/value
  environment: python / numpy / scipy / numba / pillow versions, platform, cpu, PYTHONHASHSEED
  outputs    : [{path, sha256, bytes}]
  producer_report : the producer's own report.json keys that carry provenance (copied, not
                    reinterpreted)

Nothing here edits a generation's existing files; it only ADDS the provenance sidecar to a
generation created by a tracked run. Historical generations are backfilled in the central
registry instead (their directories are left exactly as they are).
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import platform
import shutil
import sys
from datetime import datetime
from pathlib import Path

SCHEMA = "cearoi-provenance-v1"
PROJECT = Path(__file__).resolve().parents[3]
MOD = PROJECT / "v3_new_world/modeling"
SCRIPTS = MOD / "scripts"
REGISTRY = MOD / "registry"
CODE_STORE = REGISTRY / "code_store"

PROV_KEYS = ("producer", "authority", "date", "tag", "inputs", "input_graph", "provenance",
             "baseline", "ported_from", "constants", "parameters", "params", "args", "freeze",
             "variant", "purpose", "sources", "source", "seed", "seeds", "project_seed",
             "seed_schema", "notes", "status", "supersedes", "superseded_by")


def sha256(p: Path, bufsize: int = 1 << 22) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(bufsize), b""):
            h.update(b)
    return h.hexdigest()


def rel(p: Path) -> str:
    try:
        return str(Path(p).resolve().relative_to(PROJECT)).replace("\\", "/")
    except ValueError:
        return str(p).replace("\\", "/")


# ---------------------------------------------------------------- code ----
def local_imports(py: Path, search=(SCRIPTS,)) -> list[Path]:
    """Recursive closure of project-local modules imported by a script (static, AST)."""
    seen, out, todo = set(), [], [Path(py).resolve()]
    while todo:
        f = todo.pop()
        if f in seen or not f.exists():
            continue
        seen.add(f)
        if f != Path(py).resolve():
            out.append(f)
        try:
            tree = ast.parse(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        names = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                names.update(a.name.split(".")[0] for a in n.names)
            elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
                names.add(n.module.split(".")[0])
            elif isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "import_module" \
                    and n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
                names.add(n.args[0].value.split(".")[0])
        for nm in names:
            for d in search:
                cand = Path(d) / f"{nm}.py"
                if cand.exists():
                    todo.append(cand.resolve())
    return sorted(out)


def store_code(p: Path) -> dict:
    """Content-addressed copy of a code file into registry/code_store (idempotent)."""
    p = Path(p)
    h = sha256(p)
    dst = CODE_STORE / h[:2] / f"{h}{p.suffix}"
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)
    return dict(path=rel(p), sha256=h, bytes=p.stat().st_size, stored=rel(dst))


def code_record(producer: Path) -> dict:
    return dict(producer=store_code(producer),
                closure=[dict(module=f.stem, **store_code(f)) for f in local_imports(producer)],
                code_store=rel(CODE_STORE))


# --------------------------------------------------------- environment ----
def environment() -> dict:
    env = dict(python=sys.version.split()[0], executable=sys.executable,
               platform=platform.platform(), machine=platform.machine(),
               processor=platform.processor(),
               PYTHONHASHSEED=os.environ.get("PYTHONHASHSEED"),
               thread_env={k: os.environ[k] for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
                                                      "MKL_NUM_THREADS", "NUMBA_NUM_THREADS")
                           if k in os.environ})
    for mod in ("numpy", "scipy", "numba", "PIL", "matplotlib", "skimage", "cv2"):
        try:
            m = __import__(mod)
            env[mod] = getattr(m, "__version__", "?")
        except Exception:
            pass
    return env


# ------------------------------------------------------------- reports ----
def harvest(obj, keys=PROV_KEYS, depth=0):
    """Pull provenance-bearing keys out of a producer's own JSON (top level + one down)."""
    out = {}
    if not isinstance(obj, dict):
        return out
    for k, v in obj.items():
        kl = str(k).lower()
        if kl in keys or "seed" in kl or "authority" in kl or "ruling" in kl:
            out[k] = v
        elif depth == 0 and isinstance(v, dict):
            sub = harvest(v, keys, 1)
            if sub:
                out[k] = sub
    return out


def seeds_of(harvested: dict) -> dict:
    s = {}

    def walk(o, pre=""):
        if isinstance(o, dict):
            for k, v in o.items():
                if "seed" in str(k).lower():
                    s[pre + str(k)] = v
                elif isinstance(v, dict):
                    walk(v, pre + str(k) + ".")
    walk(harvested)
    return s


def parse_argv(argv: list[str]) -> dict:
    out, i = {}, 0
    while i < len(argv):
        t = argv[i]
        if t.startswith("--"):
            k = t[2:]
            if "=" in k:
                k, v = k.split("=", 1); out[k] = v
            elif i + 1 < len(argv) and not argv[i + 1].startswith("--"):
                out[k] = argv[i + 1]; i += 1
            else:
                out[k] = True
        i += 1
    return out


def files_of(target: Path) -> list[dict]:
    target = Path(target)
    fs = [target] if target.is_file() else sorted(p for p in target.rglob("*") if p.is_file())
    return [dict(path=rel(f), sha256=sha256(f), bytes=f.stat().st_size) for f in fs
            if not f.name.endswith(".provenance.json") and f.name != "PROVENANCE.json"]


def write_provenance(target: Path, record: dict) -> Path:
    """Write PROVENANCE.json into a generation dir (or <file>.provenance.json). Refuses to
    overwrite an existing provenance file."""
    target = Path(target)
    dst = target / "PROVENANCE.json" if target.is_dir() else target.with_name(target.name + ".provenance.json")
    if dst.exists():
        raise SystemExit(f"REFUSED: {rel(dst)} exists (provenance is immutable)")
    record = dict(schema=SCHEMA, generation=target.name,
                  written=datetime.now().isoformat(timespec="seconds"), **record)
    dst.write_text(json.dumps(record, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return dst
