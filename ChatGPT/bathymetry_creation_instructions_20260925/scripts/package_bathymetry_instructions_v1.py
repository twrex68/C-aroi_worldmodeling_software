"""Validate and preserve a bathymetry creation instruction package; no model run."""
from pathlib import Path
from datetime import datetime
import json
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "ChatGPT/bathymetry_creation_instructions_20260925"
OUT = BASE / "package_provenance_v1"
sys.path.insert(0, str(ROOT / "v3_new_world/modeling/scripts"))
import cearoi_provenance_v1 as PV

names = ["BATHYMETRY_CREATION_INSTRUCTIONS.md", "REFERENCE_AND_FEATURE_ATLAS.md", "PROTECTION_AND_BUILD_CONTRACT.json"]
contract = json.loads((BASE / names[2]).read_text(encoding="utf-8"))
assert contract["status"] == "instruction_template_not_spatially_populated_not_a_model_generation"
links, counts = [], {}
for name in names[:2]:
    content = (BASE / name).read_text(encoding="utf-8")
    counts[name] = len(content.split())
    for first, second in re.findall(r"\]\((?:<([^>]+)>|([^\s)]+))\)", content):
        target = first or second
        if target.startswith("https://"):
            links.append(dict(document=name, target=target, kind="external_primary_source"))
        else:
            path = Path(target)
            if not path.is_file():
                raise FileNotFoundError(f"{name}: {target}")
            links.append(dict(document=name, target=target, kind="local", exists=True))

recipes = {
    "M01": [1, 2], "M02": [3, 15], "M03": [4, 5], "M04": [6],
    "M05": [7], "M06": [8, 9], "M07": [10, 11, 12], "M08": [13, 14],
    "M09": [16, 17, 18], "M10": [19, 20], "M11": [21, 22],
    "M12": [23], "M13": [24], "M14": [25],
}
assert list(recipes) == contract["creation"]["recipe_ids"]
assert sorted(family for values in recipes.values() for family in values) == list(range(1, 26))
atlas = (BASE / names[1]).read_text(encoding="utf-8")
assert all(f"**{recipe} " in atlas for recipe in recipes)

sources = [
    "AGENTS.md", "ChatGPT/AGENTS.md", "prompts/CEAROI_MASTER_PROMPT_physical.md",
    "CEAROI_CURRENT_STATE_MANIFEST.md",
    "AUTHOR_RULINGS_2026-09-19_R14.md",
    "AUTHOR_RULINGS_2026-09-21_R42.md",
    "AUTHOR_RULINGS_2026-09-21_R43.md",
    "AUTHOR_RULINGS_2026-09-21_R44.md",
    "AUTHOR_RULINGS_2026-09-21_R45.md",
    "AUTHOR_RULINGS_2026-09-22_R47.md",
    "AUTHOR_RULINGS_2026-09-22_R50.md",
    "AUTHOR_RULINGS_2026-09-22_R56.md",
    "AUTHOR_RULINGS_2026-09-22_R64.md",
    "AUTHOR_RULINGS_2026-09-22_R65.md",
    "AUTHOR_RULINGS_2026-09-22_R66.md",
    "AUTHOR_RULINGS_2026-09-22_R67.md",
    "AUTHOR_RULINGS_2026-09-22_R71.md",
    "canon_final/03_oceans_winds_currents_REFRESHER.md",
    "guidelines/L4_ocean_currents.md",
    "ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md",
    "ChatGPT/terrain_fidelity_review_20260925/REFERENCE_INDEX.md",
    "ChatGPT/terrain_fidelity_review_20260925/reference_review_v1/report.json",
    "ChatGPT/world_stitch_instructions_20260925/WORLD_STITCH_INSTRUCTIONS.md",
    "v3_new_world/modeling/intermediates/rf1/l2_marine_registry_v2.json",
    "v3_new_world/modeling/intermediates/rf1/bathymetry_20260922_v7/gates_v4.json",
    "v3_new_world/modeling/scripts/c1_bathymetry_stageb_v7.py",
    "v3_new_world/modeling/scripts/c1_bathymetry_gates_v4.py",
    "v3_new_world/modeling/scripts/cearoi_passages_v1.py",
    "v3_new_world/modeling/scripts/cearoi_metric_v1.py",
]
for rel in sources:
    if not (ROOT / rel).is_file():
        raise FileNotFoundError(rel)
OUT.mkdir(exist_ok=False)
inputs = []
for rel in sources:
    path = ROOT / rel
    dest = OUT / "source_snapshot" / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, dest)
    digest = PV.sha256(path)
    assert digest == PV.sha256(dest)
    inputs.append(dict(path=rel, sha256=digest, snapshot=dest.relative_to(OUT).as_posix()))

image_base = ROOT / "Review/3rd party Reference images/topography and bathymetry"
for name in ["Bathymetric 1.jpg", "island topo and bathy.jpg", "North-Atlantic-Bathymetry-Topography-map-Etopo2-NOOA-with-location-of-the-Grand-611351650.jpg"]:
    path = image_base / name
    inputs.append(dict(path=path.relative_to(ROOT).as_posix(), sha256=PV.sha256(path),
        role="reference image inspected again for this handoff; hash only; image not copied"))
deliverables = [dict(path=(BASE/name).relative_to(ROOT).as_posix(), sha256=PV.sha256(BASE/name)) for name in names]
external_urls = sorted({r["target"] for r in links if r["kind"] == "external_primary_source"})
(OUT / "external_source_index.json").write_text(json.dumps(dict(
    accessed_for_handoff="2026-09-25", urls=external_urls,
    scope="Primary web documentation consulted; citations in deliverables. No Earth raster downloads or quantitative window measurements performed."
), indent=2, ensure_ascii=False), encoding="utf-8")
(OUT / "recipe_index.json").write_text(json.dumps(dict(
    namespace="M ids are this instruction set; B ids are the adopted marine annex families",
    recipes={k:[f"B{value:02d}" for value in v] for k,v in recipes.items()},
    placement_status="not_spatially_assigned; each requires province eligibility and protection checks"
), indent=2), encoding="utf-8")
validation = dict(
    scope="Instruction/contract/reference-index validation only; no marine field or pilot execution",
    contract_json_valid=True,
    required_runtime_inputs_unpopulated=True,
    local_links_checked=sum(x["kind"] == "local" for x in links),
    links=links, word_counts=counts,
    recipe_count=len(recipes), annex_families_covered=25,
    source_snapshots_checked=len(sources), inspected_image_hashes=3,
    external_sources=len(external_urls), deliverables=deliverables,
)
(OUT / "validation.json").write_text(json.dumps(validation, indent=2, ensure_ascii=False), encoding="utf-8")
manifest = dict(created=datetime.now().astimezone().isoformat(),
    status="creation_instruction_handoff_not_model_release",
    inputs=inputs, deliverables=deliverables, validation="validation.json",
    note="Historical source documents are preserved as evidence; latest rulings and the current user protection scope govern over superseded values.")
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
PV.write_provenance(OUT, dict(
    why=dict(authority="Author protected fine-bathymetry instruction request 2026-09-25; R73-1",
        reason="Preserve explicit marine creation instructions, reference/recipe atlas, protection contract and consulted sources",
        requested_by="author via Codex"),
    run=dict(command=sys.argv, cwd=str(Path.cwd()), return_code=0),
    code=PV.code_record(Path(__file__)), inputs=inputs+deliverables,
    freeze=None, seeds={}, parameters=dict(model_run=False, recipe_count=14, family_count=25),
    environment=PV.environment(), outputs=PV.files_of(OUT), producer_report=manifest,
    note="No production terrain, marine geometry, climate, hydrology, canon or current-build pointer changed.",
))
print(json.dumps(dict(package=str(OUT), local_links=validation["local_links_checked"],
    recipes=len(recipes), families=25, word_counts=counts, source_snapshots=len(sources)), ensure_ascii=False))
