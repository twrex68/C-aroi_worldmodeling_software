"""Inventory existing source and model assets without importing or executing models.

Run with the approved project Python. Source descriptions/imports/CLI flags are
static observations, not certification. Large data are statted, not hashed;
the seven explicitly selected authored controls are hashed for Git LFS.
"""
from __future__ import annotations

import ast
import csv
import hashlib
import importlib.metadata as metadata
import json
import os
import platform
import re
import sys
import warnings
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
HOME = PROJECT / "ChatGPT/project_repository_20261009"
CATALOG = HOME / "catalog"
LOCAL = HOME / ".local"
SOURCE_EXT = {".py", ".sh", ".ps1", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".html", ".css", ".ipynb", ".r", ".sql", ".bat", ".cmd"}
SKIP_DIR = {".git", ".venv", "venv", ".python-packages", "node_modules", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".local"}
SENSITIVE_NAMES = {".env", ".netrc", ".npmrc", ".pypirc", "credentials", "settings.local.json"}
CONTROLS = [f"Review/overlays and ai output/S13_compositions/control_{slug}-b1_full.json"
            for slug in ("AUF1", "AUF2", "AUF3", "ETF", "KEF", "KTF", "LPF")]


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def walk(root):
    stack = [root]
    while stack:
        directory = stack.pop()
        try:
            with os.scandir(directory) as entries:
                ordered = sorted(entries, key=lambda e: e.name.casefold())
            for entry in ordered:
                if entry.is_symlink():
                    continue
                if entry.is_dir(follow_symlinks=False):
                    if entry.name not in SKIP_DIR:
                        stack.append(Path(entry.path))
                elif entry.is_file(follow_symlinks=False):
                    yield Path(entry.path), entry.stat(follow_symlinks=False)
        except OSError as exc:
            raise RuntimeError(f"Inventory could not read {directory}: {exc}") from exc


def area_for(rel):
    parts = rel.split("/")
    if "source_snapshot" in parts or "sources" in parts or "snapshot_v1" in parts:
        return "reference_snapshot"
    if "intermediates" in parts or "backups" in parts or parts[0] == "_archive-legacy":
        return "archived_or_generated_source"
    if rel.startswith("v3_new_world/modeling/scripts/"):
        return "production_patchers" if "/_" in rel else "production_scripts"
    if rel.startswith("v3_new_world/modeling/registry/code_store/"):
        return "provenance_code_store"
    if parts[0] in {"modeling", "Claude outputs"}:
        return "earlier_model_code"
    if parts[0] == "ChatGPT":
        return "codex_reviews_and_tools"
    return "other_project_source"


def static_info(path, digest, cache):
    if digest in cache:
        return cache[digest]
    info = {"description": "", "imports": [], "cli_flags": [], "parse_status": "not_python"}
    if path.suffix.lower() == ".py":
        try:
            raw = path.read_bytes()
            # ast.parse handles Python encoding cookies from bytes.
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", SyntaxWarning)
                tree = ast.parse(raw, filename=str(path))
            doc = ast.get_docstring(tree) or ""
            info["description"] = " ".join(doc.split())[:260]
            imports, flags = set(), set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imports.update(n.name.split(".")[0] for n in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                    imports.add(node.module.split(".")[0])
                elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument":
                    flags.update(n.value for n in node.args if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.startswith("--"))
            info.update(imports=sorted(imports), cli_flags=sorted(flags), parse_status="parsed")
        except (SyntaxError, UnicodeError, OSError, ValueError) as exc:
            info["parse_status"] = type(exc).__name__
    else:
        try:
            lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()[:12]
            info["description"] = " ".join(line.strip().lstrip("# ") for line in lines if line.strip())[:260]
        except OSError:
            info["parse_status"] = "unreadable"
    cache[digest] = info
    return info


def configure(argv=None):
    """Optional dated snapshots. With no arguments the original catalogue paths are used unchanged."""
    import argparse
    global PROJECT, CATALOG, LOCAL
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="project root to scan (default: the checkout containing this tool)")
    parser.add_argument("--out", type=Path, help="new catalogue directory; must not already contain files. "
                        "The asset inventory goes to <out>/.local/ (Git-ignored).")
    args = parser.parse_args(argv)
    if args.root is not None:
        PROJECT = args.root.resolve()
        if not (PROJECT / "ChatGPT/project_repository_20261009").is_dir():
            parser.error(f"--root does not look like the project root: {PROJECT}")
    if args.out is not None:
        out = args.out.resolve()
        if out.exists() and any(out.iterdir()):
            parser.error(f"--out already contains files; choose a new snapshot directory: {out}")
        CATALOG, LOCAL = out, out / ".local"
    return CATALOG


def main(argv=None):
    configure(argv)
    skip_prefixes = {"ChatGPT/project_repository_20261009/catalog/"}
    try:
        skip_prefixes.add(CATALOG.resolve().relative_to(PROJECT.resolve()).as_posix() + "/")
    except ValueError:
        pass  # output outside the scanned root
    CATALOG.mkdir(parents=True, exist_ok=True)
    LOCAL.mkdir(parents=True, exist_ok=True)
    scanned_at = datetime.now(timezone.utc).isoformat()
    sources, assets, families = [], [], defaultdict(list)
    totals, source_totals, cache = defaultdict(lambda: [0, 0]), Counter(), {}
    imports_by_area = defaultdict(set)
    local_modules = set()
    generations = []
    counts = Counter()
    for path, stat in walk(PROJECT):
        rel = path.relative_to(PROJECT).as_posix()
        if any(rel.startswith(prefix) for prefix in skip_prefixes):
            continue
        top = rel.split("/")[0] if "/" in rel else "(root files)"
        totals[top][0] += 1
        totals[top][1] += stat.st_size
        counts["files"] += 1
        if path.name in SENSITIVE_NAMES or path.name.startswith(".env."):
            counts["sensitive_paths_omitted"] += 1
            continue
        if path.suffix.lower() in SOURCE_EXT:
            digest = sha256(path)
            area = area_for(rel)
            info = static_info(path, digest, cache)
            sources.append({"path": rel, "area": area, "bytes": stat.st_size, "sha256": digest, **info})
            source_totals[area] += 1
            imports_by_area[area].update(info["imports"])
            local_modules.add(path.stem)
            if path.suffix.lower() == ".py" and area not in {"provenance_code_store", "reference_snapshot", "archived_or_generated_source"}:
                family = re.sub(r"_v\d+(?=_|$)", "_vN", path.stem)
                families[(area, family)].append(rel)
        else:
            assets.append((rel, stat.st_size, stat.st_mtime_ns, path.suffix.lower()))
        if path.name == "PROVENANCE.json" or path.name.endswith(".provenance.json"):
            generations.append(rel)
        if counts["files"] % 25000 == 0:
            print(f"Scanned {counts['files']:,} project files; {len(sources):,} source files", flush=True)
    sources.sort(key=lambda row: row["path"].casefold())
    with (CATALOG / "code_inventory.csv").open("w", encoding="utf-8", newline="") as f:
        fields = ["path", "area", "bytes", "sha256", "parse_status", "description", "imports", "cli_flags"]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in sources:
            writer.writerow({**row, "imports": ";".join(row["imports"]), "cli_flags": ";".join(row["cli_flags"])})
    with (LOCAL / "asset_inventory.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["project_relative_path", "bytes", "mtime_ns", "extension", "verification"])
        for row in sorted(assets):
            writer.writerow([*row, "size_and_mtime_only_not_content_verified"])
    with (CATALOG / "generation_provenance_paths.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["path", "meaning"])
        for rel in sorted(generations):
            writer.writerow([rel, "provenance_file_present_not_generation_acceptance"])
    control_rows = []
    for rel in CONTROLS:
        path = PROJECT / rel
        if not path.is_file():
            raise SystemExit(f"Expected authored control missing: {rel}")
        control_rows.append({"path": rel, "bytes": path.stat().st_size, "sha256": sha256(path), "storage": "git_lfs", "state": "staged_author_controls_not_final_terrain"})
    write_json(CATALOG / "authored_controls.json", {"schema": "cearoi-controls-manifest-v1", "controls": control_rows})
    family_rows = [{"area": area, "family": family, "paths": sorted(paths), "status": "inventory_only_latest_filename_is_not_approval"}
                   for (area, family), paths in sorted(families.items())]
    write_json(CATALOG / "model_families.json", {"schema": "cearoi-static-model-families-v1", "families": family_rows})
    # The existing approved Python supplies observational version information.
    package_map = metadata.packages_distributions()
    observed = sorted((imports_by_area["production_scripts"] | imports_by_area["production_patchers"]) - local_modules - set(sys.stdlib_module_names))
    distributions = set()
    unresolved = []
    for name in observed:
        if name in package_map:
            distributions.update(package_map[name])
        else:
            unresolved.append(name)
    # Record the installed JIT backend as a known runtime dependency of numba.
    if any(name.lower() == "numba" for name in distributions):
        try:
            metadata.version("llvmlite")
            distributions.add("llvmlite")
        except metadata.PackageNotFoundError:
            unresolved.append("llvmlite (numba backend)")
    packages = [{"name": name, "version": metadata.version(name)} for name in sorted(distributions, key=str.lower)]
    write_json(CATALOG / "environment_observed.json", {
        "schema": "cearoi-observed-environment-v1", "python_executable": sys.executable,
        "python": platform.python_version(), "platform": platform.platform(),
        "architecture": platform.machine(), "packages_matching_static_imports": packages,
        "unresolved_imports": unresolved, "import_scope": "production_scripts and production_patchers; relative imports and vendored code-store dependencies excluded",
        "meaning": "Observed environment and static imports; not an installation specification or validated runtime closure."})
    with (CATALOG / "requirements.observed.txt").open("w", encoding="utf-8", newline="\n") as f:
        f.write("# Observed versions only. Do not install automatically; read ENVIRONMENT.md.\n")
        for package in packages:
            f.write(f"{package['name']}=={package['version']}\n")
    parse_errors = [{"path": row["path"], "status": row["parse_status"]} for row in sources if row["parse_status"] not in {"parsed", "not_python"}]
    write_json(CATALOG / "inventory_summary.json", {
        "schema": "cearoi-project-inventory-v1", "scanned_at_utc": scanned_at,
        "project_root": str(PROJECT), "files": counts["files"], "source_files": len(sources),
        "source_bytes": sum(row["bytes"] for row in sources), "unique_source_sha256": len(cache),
        "total_project_bytes_excluding_git_and_caches": sum(row[1] for row in totals.values()),
        "top_level": {key: {"files": value[0], "bytes": value[1]} for key, value in sorted(totals.items())},
        "source_areas": dict(sorted(source_totals.items())), "static_parse_errors": parse_errors,
        "provenance_files": len(generations), "authored_control_bytes": sum(row["bytes"] for row in control_rows),
        "sensitive_paths_omitted": counts["sensitive_paths_omitted"],
        "excluded_directory_names": sorted(SKIP_DIR), "data_verification": "Asset inventory records file size/mtime only; no full-grid content hashing or backup was performed."})
    print(json.dumps({"source_files": len(sources), "project_files": counts["files"], "project_GiB": round(sum(row[1] for row in totals.values()) / 2**30, 2),
                      "source_MiB": round(sum(row["bytes"] for row in sources) / 2**20, 2), "provenance_files": len(generations),
                      "authored_control_MiB": round(sum(row["bytes"] for row in control_rows) / 2**20, 2), "static_parse_errors": len(parse_errors), "source_areas": dict(source_totals)}, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
