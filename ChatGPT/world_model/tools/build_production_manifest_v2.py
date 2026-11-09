"""Compile lp_production_manifest_v2.json from v1 plus the 8 November records.

v2 carries exactly what the reconciliation and alignment review specify
(LP_VERSION_RECONCILIATION_2026-11-08.md; LP_ALIGNMENT_REVIEW_2026-11-07.md phase 2):
the reconciled uplift v35 pin, the new fit_floor stage on v64 under the committed r5
contract, the runner v60 binding block with the stored stage-alias map, the D13
environment lock read from the newest tracked-run provenance record, the accepted
carving lineage as immutable evidence, and the 8 November coverage summary. v1 stays
immutable; this tool refuses to run if any reconciled producer identity has drifted
from its recorded approval. Compiling v2 authorizes nothing: production_authorized
stays false, all gates stay open, and blocked district footprints stay blocked.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from world_model.safe_io import file_identity  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PROFILES = ROOT / "ChatGPT/world_model/profiles"
V1 = PROFILES / "lp_production_manifest_v1.json"
V2 = PROFILES / "lp_production_manifest_v2.json"
RUNNER = "v3_new_world/modeling/scripts/c1_s12_medium_chain_v60.py"

# From the approval records (LP_VERSION_RECONCILIATION_2026-11-08.md); a drifted
# file refuses the build rather than silently re-pinning.
RECONCILED = {
    "v3_new_world/modeling/scripts/l3_uplift_field_v35.py":
        "af56776427f9f5eae4ba7d0a78b3619f0d266ec2161458d26f65c50d7bbd14cd",
    "v3_new_world/modeling/scripts/l3_mountain_lem_v63.py":
        "e17a634aa0637b32a5f4dac5b3ba698c19dcf210904e2ac9039c25b6a667f22c",
    "v3_new_world/modeling/scripts/l3_mountain_lem_v64.py":
        "2ffa7a3e7bcb3a9f41589ed5222ba42d5d46f949a9295cd19860aa1288d5bf25",
}
FIT_FLOOR_CONTRACT = ("ChatGPT/world_model/evidence/LP_R04_20261025/"
                      "downstream_fit_floor_20261030_r5.contract.json")
# Newest tracked-run provenance in Git by run.started (the D13 selection criterion).
ENVIRONMENT_SOURCE = ("v3_new_world/modeling/intermediates/rf1/"
                      "downstream_review_20261030_carved_interiors_lp/"
                      "drainage_integrity_20261030_native_continuation_lp/PROVENANCE.json")
COVERAGE_MATRIX = ("ChatGPT/world_model/evidence/LP_R04_20261025/"
                   "subclass_coverage_20261108/COVERAGE_MATRIX.json")
COVERAGE_MATRIX_SHA256 = "453e82c85ad5102a4a14f098e674cc4485f54204b9543b624b4769f45fcbdce0"
ACCEPTED_SURFACE_SHA256 = "cfae6f438fc2205a4bf3cea35632a38fd579846a574f50bfea88464f544b46b1"


def sha(rel):
    return file_identity(ROOT / rel)["sha256"]


def main():
    doc = json.loads(V1.read_text(encoding="utf-8"))
    doc["derived_from"] = {"path": "ChatGPT/world_model/profiles/lp_production_manifest_v1.json",
                           "sha256": sha("ChatGPT/world_model/profiles/lp_production_manifest_v1.json"),
                           "immutability": "v1 is retained unchanged as the 7 November planning record"}

    for rel, recorded in RECONCILED.items():
        actual = sha(rel)
        assert actual == recorded, f"reconciled producer drifted: {rel} {actual}"

    stages = []
    for stage in doc["stages"]:
        stage = dict(stage)
        if stage["id"] == "uplift":
            stage["candidate_path"] = "v3_new_world/modeling/scripts/l3_uplift_field_v35.py"
            stage["state"] = "reconciled_bed_completion_fine_integration_pending"
        if stage["id"] == "seams":
            stage["depends_on"] = ["fit_floor" if d == "mountain_carve" else d
                                   for d in stage["depends_on"]]
        stages.append(stage)
        if stage["id"] == "mountain_carve":
            stages.append({"id": "fit_floor",
                           "candidate_path": "v3_new_world/modeling/scripts/l3_mountain_lem_v64.py",
                           "depends_on": ["mountain_carve"],
                           "retained_spacing_m": 25,
                           "state": "approved_floor_repair_r5_contract_fine_integration_pending"})
    doc["stages"] = stages

    code = {row["path"]: row for row in doc["code"]}
    for rel in list(RECONCILED) + [RUNNER]:
        code[rel] = {"path": rel, "sha256": sha(rel)}
    doc["code"] = sorted(code.values(), key=lambda row: row["path"])

    doc["runner_binding"] = {
        "runner_path": RUNNER,
        "runner_sha256": sha(RUNNER),
        "extraction_schema": "runner-bindings-v3",
        "producer_root": "v3_new_world/modeling/scripts",
        "stage_aliases": {
            "uplift": ["stageC"],
            "mountain_carve": ["stageD"],
            "seams": ["seam"],
            "glacial": ["stageE"],
            "plains_fit": ["stageF"],
            "interiors": ["interiors_a", "dynamic:Path(P_).name.split('_' + G)[0]"],
            "spikes": ["spike"],
            "sea_cliff": ["collapse"],
            "drainage": ["dynamic:Path(out).name.split('_' + G)[0]"],
            "routing_qa": ["routingQA"],
        },
        "stage_command_roots": {"gis_export": ""},
        "null_path": "no --bind flag preserves runner v59's selections; the hold wording is the "
                     "one specified unconditional change (it reads land_spacing_m from this manifest)",
        "meaning": "static selection and pinned-identity verification only; per-swap window proofs "
                   "are pending integration work; no launch, qualification or acceptance authority",
    }

    env_record = json.loads((ROOT / ENVIRONMENT_SOURCE).read_text(encoding="utf-8"))
    environment = env_record["environment"]
    doc["environment_lock"] = {
        "source": {"path": ENVIRONMENT_SOURCE, "sha256": sha(ENVIRONMENT_SOURCE)},
        "selection": "newest tracked-run PROVENANCE.json in Git by run.started (D13)",
        "python": environment["python"],
        "platform": environment["platform"],
        "packages": {name: environment[name] for name in
                     ("numpy", "scipy", "numba", "PIL", "matplotlib") if name in environment},
        "meaning": "the producer environment the accepted lineage actually ran under; a different "
                   "environment needs its own qualification, not a silent version drift",
    }

    doc["accepted_lineage"] = {
        "meaning": "immutable accepted evidence, distinct from integration candidates "
                   "(LP_VERSION_RECONCILIATION_2026-11-08.md); the v7 local-repair surface is a "
                   "completed accepted artifact, not a stage to re-run",
        "records": [
            {"name": "bed_completion_field", "authority": "R151",
             "generation": "v3_new_world/modeling/intermediates/rf1/uplift_field_20261029_bed_completion_c35_lp",
             "producer": "v3_new_world/modeling/scripts/l3_uplift_field_v35.py",
             "producer_sha256": RECONCILED["v3_new_world/modeling/scripts/l3_uplift_field_v35.py"]},
            {"name": "selected_carving", "authority": "R151; bed-derivative review",
             "generation": "v3_new_world/modeling/intermediates/rf1/mountain_lem_20261030_lone225_carve_v63_lp",
             "producer": "v3_new_world/modeling/scripts/l3_mountain_lem_v63.py",
             "producer_sha256": RECONCILED["v3_new_world/modeling/scripts/l3_mountain_lem_v63.py"]},
            {"name": "accepted_local_drainage_repair_surface",
             "authority": "author acceptance, 30 October (carving/outlet kept)",
             "path": "v3_new_world/modeling/intermediates/rf1/drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy",
             "sha256": ACCEPTED_SURFACE_SHA256, "local_only": True},
            {"name": "approved_fit_floor_contract",
             "authority": "Author approved existing fit-floor repair and 750 total path events, 30 October; R151",
             "path": FIT_FLOOR_CONTRACT, "sha256": sha(FIT_FLOOR_CONTRACT),
             "producer": "v3_new_world/modeling/scripts/l3_mountain_lem_v64.py",
             "producer_sha256": RECONCILED["v3_new_world/modeling/scripts/l3_mountain_lem_v64.py"]},
        ],
    }

    # 8 November author approval of the proposed execution allowance (Operating Law
    # section 8). The approval changes resource accounting only: gates, bank scope,
    # authored-feature decisions and terrain acceptance are untouched by it.
    doc["integration_proposal"]["limits"]["status"] = "approved_by_author"
    doc["integration_proposal"]["approval"] = {
        "date": "2026-11-08",
        "verbatim": "Yes, approved",
        "question": "Approve the proposed 8 h / 8-attempt / 12-layout integration allowance now?",
        "recorded_in": "ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md "
                       "(8 November, allowance approval entry)",
        "scope": "replaces the remaining time/attempt/layout allocations; prior usage retained; "
                 "no gate, bank scope or terrain acceptance is approved by it",
    }

    doc["coverage"] = {
        "pass": "ChatGPT/world_model/LP_COVERAGE_BINDING_2026-11-08.md",
        "matrix": {"path": COVERAGE_MATRIX, "sha256": COVERAGE_MATRIX_SHA256, "local_only": True},
        "mapped_instances": 105, "bound_partial": 1, "blocked": 104,
        "meaning": "blocked footprints stay blocked until their subclass banks and the author's "
                   "scope decisions exist; the gap list is the delivered product of the pass",
    }
    assets = {row["path"]: row for row in doc["local_assets"]}
    assets[COVERAGE_MATRIX] = {"path": COVERAGE_MATRIX, "sha256": COVERAGE_MATRIX_SHA256}
    doc["local_assets"] = sorted(assets.values(), key=lambda row: row["path"])

    text = json.dumps(doc, indent=1, ensure_ascii=False) + "\n"
    with V2.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(text)
    print(V2)


if __name__ == "__main__":
    main()
