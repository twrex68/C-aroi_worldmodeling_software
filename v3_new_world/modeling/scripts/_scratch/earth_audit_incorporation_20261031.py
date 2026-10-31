"""Bounded read-only reproduction/geometry and real CLI hold qualification.

One new receipt only. Does not run any terrain producer, modify consultant
evidence, or claim that interpolating a coarse raster creates fine terrain.
"""
from pathlib import Path
import ast
import hashlib
import importlib.util
import json
import math
import os
import subprocess
import sys
import time

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parents[2]
sys.path.insert(0, str(SCRIPTS))
os.chdir(SCRIPTS)
os.environ.update(OMP_NUM_THREADS="4", OPENBLAS_NUM_THREADS="4", MKL_NUM_THREADS="4")
import numpy as np
import cearoi_s12_sheet_geom_v1 as SGEO


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    started = time.perf_counter()
    audit_dir = ROOT / "consulting - claude/2026-10-31_earth_reference_audit"
    audit = audit_dir.parent / "2026-10-31_earth_reference_terrain_update_audit.md"
    measure = audit_dir / "measure_stageF_samples.py"
    expected = audit_dir / "stageF_measure.json"
    run = subprocess.run([sys.executable, "-B", str(measure), str(SCRIPTS),
                          str(SCRIPTS.parent / "intermediates/rf1")],
                         capture_output=True, text=True, timeout=60, check=True)
    reproduced = json.loads(run.stdout)
    assert reproduced == json.loads(expected.read_text(encoding="utf-8"))

    height, width = 7572, 8192
    geom = SGEO.sheet_geom("lp", height, width)
    # Sum the installed per-cell geometry in bounded strips, including rotation
    # and latitude variation. This is area-equivalent sizing, NOT a chosen CRS
    # or a count of the eventual rectangular projected tile/halo allocation.
    area = 0.0
    minimum, maximum = math.inf, 0.0
    xs = np.arange(width, dtype=np.float64)
    for y in range(0, height, 32):
        ys = np.arange(y, min(y + 32, height), dtype=np.float64)
        cell_area = np.asarray(geom.geom_grid(ys, xs)["area_km2"])
        assert np.isfinite(cell_area).all() and (cell_area > 0).all()
        area += float(cell_area.sum(dtype=np.float64))
        minimum = min(minimum, float(cell_area.min()))
        maximum = max(maximum, float(cell_area.max()))
    fine_equivalent = area / (0.250 ** 2)

    before, after = [SCRIPTS / f"l3_plains_stage_v{v}.py" for v in (15, 16)]
    funcs = []
    for path in (before, after):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        funcs.append({n.name: ast.dump(n, include_attributes=False) for n in tree.body
                      if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name != "main"})
    assert funcs[0] == funcs[1], "F15/F16 non-main functions differ"

    patcher = SCRIPTS / "_s12_patchers/make_medium_chain_v44.py"
    spec = importlib.util.spec_from_file_location("chain44_patcher", patcher)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    runner = SCRIPTS / "c1_s12_medium_chain_v44.py"
    assert runner.read_bytes() == module.render()
    ast.parse(runner.read_bytes())
    sentinel = ROOT / "ChatGPT/world_model/evidence/LP_R04_20261025/UNCREATED_audit_hold_output"
    assert not sentinel.exists()
    cases = []
    for args in (["--help"], ["lp", "--dry", "--out", str(sentinel)],
                 ["--downstream-review", "--contract", str(sentinel / "absent.json")]):
        result = subprocess.run([sys.executable, "-B", str(runner), *args],
                                capture_output=True, text=True, timeout=30)
        assert result.returncode != 0
        assert "EARTH_WORKFLOW_HOLD" in result.stderr
        assert "Traceback" not in result.stderr
        assert not sentinel.exists()
        cases.append({"args": args, "returncode": result.returncode,
                      "stderr": result.stderr.strip(), "sentinel_absent": True})

    out = ROOT / "ChatGPT/world_model/evidence/LP_R04_20261025/earth_audit_incorporation_20261031.json"
    receipt = {
        "status": "AUDIT_REPRODUCED_AND_INTERIM_HOLD_VERIFIED_NOT_TERRAIN_QUALIFIED",
        "audit_sha256": digest(audit), "audit_measurement_sha256": digest(expected),
        "audit_reproduction_exact": True, "reproduced_measurement": reproduced,
        "measurement_caveat": "Audit bands use Gaussian sigma, not wavelength; LP slopes are native, not matched Earth support.",
        "lp_geometry": {"native_shape": [height, width], "native_cells": height * width,
            "native_cell_area_km2_min_max": [minimum, maximum],
            "full_frame_area_km2": area, "fine_spacing_m": 250,
            "area_equivalent_fine_cells": fine_equivalent,
            "area_equivalent_cell_ratio": fine_equivalent / (height * width),
            "area_equivalent_one_float32_GiB": fine_equivalent * 4 / 2**30,
            "caveat": "Full-frame physical-area sizing, not land-only or measured projected allocation; excludes halos, working fields, checkpoints and references.",
            "geometry_source": geom.source, "geometry_source_sha256": digest(Path(geom.source))},
        "f15_f16_non_main_functions_ast_equal": True,
        "f15_f16_caveat": "Does not prove same-binary full baseline-share null or attribute remote course shifts.",
        "runner_cli_cases": cases,
        "limits": {"seconds": 300, "no_terrain_compute": True, "no_downloads": True},
        "elapsed_seconds": time.perf_counter() - started,
        "source_sha256": {str(p.relative_to(ROOT)): digest(p) for p in
            (Path(__file__), measure, SCRIPTS / "cearoi_s12_sheet_geom_v1.py", before, after, patcher, runner)},
        "open": ["real comparator lifecycle", "tracker/profile admission and legacy bypass",
                 "semantic reference banks", "actual Earth seeded shaping", "native 250 m downstream integration"]}
    with out.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(receipt, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print(json.dumps({"receipt": str(out), "elapsed_seconds": receipt["elapsed_seconds"],
                      "lp_geometry": receipt["lp_geometry"], "cli_cases": len(cases)}, indent=2))


if __name__ == "__main__":
    main()
