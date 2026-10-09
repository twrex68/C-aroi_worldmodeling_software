"""Validate and preserve the proposed L8/L3 finishing workflow, without running it."""
from pathlib import Path
from datetime import datetime
import json
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "ChatGPT/hydrology_terrain_polish_20260925"
OUT = BASE / "package_provenance_v1"
sys.path.insert(0, str(ROOT / "v3_new_world/modeling/scripts"))
import cearoi_provenance_v1 as PV

deliverables = ["POLISH_PLAN.md", "POLISH_INSTRUCTIONS.md", "POLISH_CONTRACT_TEMPLATE.json"]
contract = json.loads((BASE / deliverables[2]).read_text(encoding="utf-8"))
assert contract["status"] == "proposed_not_piloted_not_a_production_configuration"
assert contract["apply_repairs_only_between_complete_solver_passes"] is True
assert contract["acceptance"]["unknown_consumer_impact_counts_as_pass"] is False

links = []
word_counts = {}
for name in deliverables[:2]:
    contents = (BASE / name).read_text(encoding="utf-8")
    word_counts[name] = len(contents.split())
    for target in re.findall(r"\]\((?:<([^>]+)>|([^\s)]+))\)", contents):
        raw = target[0] or target[1]
        if raw.startswith(("https://", "http://")):
            links.append(dict(document=name, target=raw, kind="external_method_source"))
            continue
        matched = re.fullmatch(r"(.*):(\d+)", raw)
        path = Path(matched[1] if matched else raw)
        if not path.is_absolute():
            path = BASE / path
        if not path.is_file():
            raise FileNotFoundError(f"Broken local link in {name}: {raw}")
        if matched:
            line = int(matched[2])
            if not 1 <= line <= len(path.read_text(encoding="utf-8").splitlines()):
                raise ValueError(f"Invalid line link: {raw}")
        links.append(dict(document=name, target=raw, kind="local", exists=True))

sources = [
    "AGENTS.md",
    "ChatGPT/AGENTS.md",
    "prompts/CEAROI_MASTER_PROMPT_physical.md",
    "AUTHOR_RULINGS_2026-09-23_R75.md",
    "AUTHOR_RULINGS_2026-09-24_R82.md",
    "AUTHOR_RULINGS_2026-09-25_R92.md",
    "AUTHOR_RULINGS_2026-09-25_R93.md",
    "AUTHOR_RULINGS_2026-09-25_R94.md",
    "AUTHOR_RULINGS_2026-09-25_R95_R97.md",
    "CEAROI_S10_COMPLETE_RECORD_2026-09-23.md",
    "CEAROI_S11_TERRAIN_DETAIL_ARCHITECTURE_2026-09-24.md",
    "ChatGPT/terrain_fidelity_review_20260925/REVIEW.md",
    "ChatGPT/terrain_fidelity_review_20260925/REFERENCE_INDEX.md",
    "ChatGPT/environmental_gap_audit_20260923/reviewer_terrain_hydrology.md",
    "v3_new_world/modeling/scripts/c1_l8_route_sheet_v16.py",
    "v3_new_world/modeling/scripts/cearoi_sheet_geom_v2.py",
    "v3_new_world/modeling/scripts/cearoi_route_v3.py",
    "v3_new_world/modeling/scripts/c1_l8_lake_field_v1.py",
]
for rel in sources:
    if not (ROOT / rel).is_file():
        raise FileNotFoundError(rel)
OUT.mkdir(exist_ok=False)
inputs = []
for rel in sources:
    source = ROOT / rel
    dest = OUT / "source_snapshot" / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)
    digest = PV.sha256(source)
    if digest != PV.sha256(dest):
        raise RuntimeError(f"Snapshot mismatch: {rel}")
    inputs.append(dict(path=rel, sha256=digest, snapshot=dest.relative_to(OUT).as_posix()))

records = []
for name in deliverables:
    path = BASE / name
    records.append(dict(path=path.relative_to(ROOT).as_posix(), sha256=PV.sha256(path)))
validation = dict(
    contract_json_valid=True,
    word_counts=word_counts,
    local_links_checked=sum(x["kind"] == "local" for x in links),
    links=links,
    source_snapshots_checked=len(inputs),
    deliverables=records,
    scope="Document/contract validation only; no model or pilot execution",
)
(OUT / "validation.json").write_text(json.dumps(validation, indent=2, ensure_ascii=False), encoding="utf-8")
manifest = dict(
    created=datetime.now().astimezone().isoformat(),
    scope="Proposed bounded hydrology/topography finishing plan and instructions",
    status="proposal; thresholds unpiloted; no physical inputs or outputs changed",
    inputs=inputs,
    deliverables=records,
    validation="validation.json",
    note="Source snapshot taken at packaging time. This describes the inspected implementation and does not certify later builds.",
)
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
PV.write_provenance(OUT, dict(
    why=dict(
        authority="Author request 2026-09-25 for a final bounded L8/L3 polishing plan; R73-1",
        reason="Preserve plan, copy-ready instructions, proposed contract and supporting source snapshot",
        requested_by="author via Codex",
    ),
    run=dict(command=sys.argv, cwd=str(Path.cwd()), return_code=0),
    code=PV.code_record(Path(__file__)),
    inputs=inputs + [dict(**x, role="proposal deliverable") for x in records],
    freeze=None,
    seeds={},
    parameters=dict(mode=contract["mode"], model_run=False),
    environment=PV.environment(),
    outputs=PV.files_of(OUT),
    producer_report=manifest,
    note="Documentation packaging only. Does not adopt the policy, run a pilot, or modify physical terrain/hydrology.",
))
print(json.dumps(dict(package=str(OUT), local_links_checked=validation["local_links_checked"],
                      source_snapshots=len(inputs), word_counts=word_counts), ensure_ascii=False))
