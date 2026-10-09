"""Create checked tile schedules and preserve the stitching instruction handoff.

No world raster is allocated, no source terrain is edited and no stitch is run.
"""
from pathlib import Path
from datetime import datetime
import ast
import csv
import json
import math
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "ChatGPT/world_stitch_instructions_20260925"
OUT = BASE / "stitch_plan_v1"
sys.path.insert(0, str(ROOT / "v3_new_world/modeling/scripts"))
import cearoi_provenance_v1 as PV

doc = BASE / "WORLD_STITCH_INSTRUCTIONS.md"
template = BASE / "STITCH_CONTRACT_TEMPLATE.json"
contract = json.loads(template.read_text(encoding="utf-8"))
grid = contract["grid"]
core = contract["execution_defaults"]["canonical_core_max_pixels"]
radius = grid["radius_km_at_handoff"]
metric_path = ROOT / "v3_new_world/modeling/scripts/cearoi_metric_v1.py"
metric_tree = ast.parse(metric_path.read_text(encoding="utf-8"))
metric_constants = {}
for node in metric_tree.body:
    if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
        for target in node.targets:
            if isinstance(target, ast.Name):
                metric_constants[target.id] = node.value.value
assert radius == metric_constants["RADIUS_KM"]
assert grid["latitude_north_degrees"] == metric_constants["WORLD_LAT_MAX"]

links = []
for a, b in re.findall(r"\]\((?:<([^>]+)>|([^\s)]+))\)", doc.read_text(encoding="utf-8")):
    target = a or b
    if target.startswith("https://"):
        links.append(dict(target=target, kind="external_primary_documentation"))
    else:
        match = re.fullmatch(r"(.*):(\d+)", target)
        path = Path(match[1] if match else target)
        if not path.is_file():
            raise FileNotFoundError(target)
        links.append(dict(target=target, kind="local", exists=True))

sources = [
    "AGENTS.md", "ChatGPT/AGENTS.md", "prompts/CEAROI_MASTER_PROMPT_physical.md",
    "AUTHOR_RULINGS_2026-09-22_R51.md",
    "CEAROI_CURRENT_STATE_MANIFEST.md",
    "CEAROI_S11_HANDOFF_2026-09-23.md",
    "CEAROI_S11_TERRAIN_DETAIL_ARCHITECTURE_2026-09-24.md",
    "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md",
    "ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md",
    "ChatGPT/hydrology_terrain_polish_20260925/POLISH_INSTRUCTIONS.md",
    "ChatGPT/terrain_fidelity_review_20260925/REFERENCE_INDEX.md",
    "ChatGPT/map_style_synthesis_20260923/STYLE_GUIDE.md",
    "v3_new_world/modeling/scripts/cearoi_metric_v1.py",
    "v3_new_world/modeling/scripts/cearoi_native_geom_v1.py",
    "v3_new_world/modeling/scripts/c1_world_stitch_v1.py",
    "v3_new_world/modeling/scripts/c1_bathymetry_stageb_v7.py",
    "v3_new_world/modeling/scripts/cearoi_render_v1.py",
    "v3_new_world/modeling/scripts/c1_tracked_run_v2.py",
]
for rel in sources:
    if not (ROOT / rel).is_file():
        raise FileNotFoundError(rel)
OUT.mkdir(exist_ok=False)

def tile_schedule(name, width, height):
    rows = []
    dlon = 360.0 / width
    dlat = 168.75 / height
    nx, ny = math.ceil(width/core), math.ceil(height/core)
    for ty in range(ny):
        y0, y1 = ty*core, min((ty+1)*core, height)
        for tx in range(nx):
            x0, x1 = tx*core, min((tx+1)*core, width)
            rows.append(dict(tile_id=f"{name}_y{ty:03d}_x{tx:03d}", tx=tx, ty=ty,
                x0=x0, x1=x1, y0=y0, y1=y1, width=x1-x0, height=y1-y0,
                lon_west=x0*dlon, lon_east=x1*dlon,
                lat_north=84.375-y0*dlat, lat_south=84.375-y1*dlat))
    # Validate a full, disjoint rectangular cover by strip intervals, not a giant mask.
    next_y = 0
    for ty in range(ny):
        strip = [r for r in rows if r["ty"] == ty]
        assert strip[0]["y0"] == next_y
        next_x = 0
        for r in strip:
            assert r["x0"] == next_x and r["width"] > 0 and r["height"] > 0
            assert r["y0"] == strip[0]["y0"] and r["y1"] == strip[0]["y1"]
            next_x = r["x1"]
        assert next_x == width
        next_y = strip[0]["y1"]
    assert next_y == height
    assert sum(r["width"]*r["height"] for r in rows) == width*height
    area = math.fsum(radius**2 * math.radians(r["lon_east"]-r["lon_west"]) *
        (math.sin(math.radians(r["lat_north"]))-math.sin(math.radians(r["lat_south"]))) for r in rows)
    expected = 4*math.pi*radius**2*math.sin(math.radians(84.375))
    assert math.isclose(area, expected, rel_tol=1e-12)
    path = OUT / f"tiles_{name}.csv"
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return dict(width=width, height=height, tile_columns=nx, tile_rows=ny,
        tile_count=len(rows), pixels=width*height, exact_disjoint_coverage=True,
        spherical_area_km2=area, float32_GiB=width*height*4/2**30,
        dlon_degrees=dlon, dlat_degrees=dlat,
        last_tile_width=rows[-1]["width"], last_tile_height=rows[-1]["height"],
        schedule=path.name, sha256=PV.sha256(path))

layouts = {
    "32k": tile_schedule("32k", *grid["world_export_shape_wh"]),
    "detailed_master": tile_schedule("detailed_master", *grid["nominal_detailed_master_shape_wh"]),
}
assert layouts["32k"]["tile_count"] == 128
assert layouts["detailed_master"]["tile_count"] == 1012
inputs = []
for rel in sources:
    source = ROOT / rel
    dest = OUT / "source_snapshot" / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)
    digest = PV.sha256(source)
    assert digest == PV.sha256(dest)
    inputs.append(dict(path=rel, sha256=digest, snapshot=dest.relative_to(OUT).as_posix()))

deliverables = [dict(path=p.relative_to(ROOT).as_posix(), sha256=PV.sha256(p)) for p in [doc, template]]
validation = dict(
    scope="Instruction package and tile-plan geometry only; no terrain, marine or hydrology arrays generated or certified",
    contract_json_valid=True,
    current_metric_constants_verified=True,
    local_links_checked=sum(x["kind"] == "local" for x in links),
    links=links,
    layouts=layouts,
    overview_shapes=grid["overview_shapes_wh"],
    equatorial_world_km_per_pixel=2*math.pi*radius/grid["world_export_shape_wh"][0],
    halo_example_float32_MiB=(core+2*64)**2*4/2**20,
    instruction_word_count=len(doc.read_text(encoding="utf-8").split()),
    source_snapshots_checked=len(inputs),
    deliverables=deliverables,
)
(OUT / "validation.json").write_text(json.dumps(validation, indent=2, ensure_ascii=False), encoding="utf-8")
manifest = dict(created=datetime.now().astimezone().isoformat(), status="instruction_handoff_not_model_release",
    inputs=inputs, deliverables=deliverables, layouts=layouts,
    note="Source snapshot records inspected implementation. Required final input generations remain unresolved until execution.")
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
PV.write_provenance(OUT, dict(
    why=dict(authority="Author final world stitching instruction request 2026-09-25; R51-5 and R73-1",
             reason="Preserve the final instruction handoff, verified subdivision schedules and supporting source snapshot",
             requested_by="author via Codex"),
    run=dict(command=sys.argv, cwd=str(Path.cwd()), return_code=0),
    code=PV.code_record(Path(__file__)), inputs=inputs+deliverables,
    freeze=None, seeds={}, parameters=dict(model_run=False, canonical_core=core),
    environment=PV.environment(), outputs=PV.files_of(OUT), producer_report=manifest,
    note="No production terrain, bathymetry, hydrology, climate or current-build pointers changed.",
))
print(json.dumps(dict(output=str(OUT), tile_counts={k:v["tile_count"] for k,v in layouts.items()},
    local_links=validation["local_links_checked"], source_snapshots=len(inputs),
    words=validation["instruction_word_count"]), ensure_ascii=False))
