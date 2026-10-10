"""Bounded source/header/analytic checks for the review; no production run."""
from pathlib import Path
import ast
import hashlib
import importlib
import json
import math
import sys
import zipfile

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "ChatGPT/model_update_review_20261009/evidence"
S = ROOT / "v3_new_world/modeling/scripts"
sys.path.insert(0, str(S))

sources = [
    "s13_complete_v1.py", "cearoi_climate_loader_v1.py", "cearoi_metric_v1.py",
    "c1_s12_medium_chain_v3.py", "l3_uplift_field_v25.py", "l3_mountain_lem_v43.py",
    "l3_seam_grade_v7.py", "l3_glacial_v10.py", "l3_fjord_extension_v1.py",
    "c1_l8_route_sheet_v16.py", "cearoi_route_v3.py", "cearoi_hydro_v2.py",
    "cearoi_hydro_v3.py", "c1_l4_air2d_v5.py", "c1_l6_precip_v10.py", "c1_l5_winds_v10.py",
]
code = {}
for name in sources:
    p = S / name
    raw = p.read_bytes()
    tree = ast.parse(raw)
    mains = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "main"]
    code[name] = dict(path=p.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest(),
                      lines=len(raw.splitlines()), main_lines=mains[0].end_lineno-mains[0].lineno+1 if mains else None)

# Read only numeric array headers, never deserialize objects.
headers = []
for p in sorted((ROOT / "v3_new_world/modeling/intermediates/rf1/opstruct_20260920_v1").glob("*_struct.npz")):
    members = []
    with zipfile.ZipFile(p) as z:
        for name in z.namelist():
            if not name.endswith(".npy"):
                continue
            with z.open(name) as f:
                version = np.lib.format.read_magic(f)
                if version == (1, 0):
                    shape, order, dtype = np.lib.format.read_array_header_1_0(f)
                elif version == (2, 0):
                    shape, order, dtype = np.lib.format.read_array_header_2_0(f)
                else:
                    raise ValueError(f"Unsupported header {version}: {p}/{name}")
            members.append(dict(name=name, shape=list(shape), dtype=str(dtype), has_object=dtype.hasobject))
    headers.append(dict(path=p.relative_to(ROOT).as_posix(), members=members))

# Run only the inspected pure numerical wind fixture functions.
wtests = importlib.import_module("test_c1_l5_winds_v10")
wind = {}
for name in sorted(n for n in dir(wtests) if n.startswith("t0") and callable(getattr(wtests, n))):
    getattr(wtests, name)()
    wind[name] = "pass"

# Exact algebraic counterexample to the current terminal-area accounting.
U, D, P, E, q = 80.0, 10.0, 10.0, 30.0, 2.0
legacy_target = U + D * P
legacy_continuous_area = legacy_target / (E-P)
consistent_area = (U + D*q)/(E-P+q)
budget_residual_at_legacy_area = U + q*(D-legacy_continuous_area) + P*legacy_continuous_area - E*legacy_continuous_area
assert math.isclose(legacy_continuous_area, 9.0)
assert math.isclose(consistent_area, 100/22)
assert math.isclose(budget_residual_at_legacy_area, -98.0)

# Quantify storage alone; these are area/spacing calculations, not timing estimates.
land_area_km2 = 155.29e6 * 2.589988110336
storage = []
for spacing_m in (1000, 250, 100, 50, 25):
    cells = land_area_km2 / (spacing_m/1000)**2
    storage.append(dict(spacing_m=spacing_m, cells=cells, float32_GiB=cells*4/2**30,
                        basis="R108 land area, lakes included; square equal-area cells; no ocean/overhead/compression"))

docs = json.loads((OUT/"audit_handoff_register.json").read_text(encoding="utf-8"))
assert len(docs) == 72
assert len({d["sha256"] for d in docs}) == 58
for d in docs:
    assert hashlib.sha256((ROOT/d["path"]).read_bytes()).hexdigest() == d["sha256"], d["path"]

result = dict(source_hashes=code, structural_npz_headers=headers, wind_v10_small_fixtures=wind,
              terminal_balance_counterexample=dict(U=U,D=D,P=P,E=E,dry_floor_runoff=q,
                  legacy_continuous_wet_area=legacy_continuous_area, consistent_continuous_wet_area=consistent_area,
                  independently_summed_residual_at_legacy_area=budget_residual_at_legacy_area,
                  scope="analytic reproduction of equation; no geographical area forecast"),
              resolution_storage=storage, audit_handoff_hashes_rechecked=len(docs),
              scope="source, safe headers, five wind fixtures, analytic budget and storage; no production simulation")
(OUT/"checked_facts.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(dict(wind_fixtures=len(wind), safe_structural_archives=len(headers),
                     object_header_count=sum(m['has_object'] for h in headers for m in h['members']),
                     document_hashes_rechecked=len(docs), land_area_km2=land_area_km2,
                     storage=storage)))
