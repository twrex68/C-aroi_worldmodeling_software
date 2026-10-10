"""Verify saved foundation evidence, source preservation and document links.

This checks delivery consistency. It does not execute numerical models or claim
terrain acceptance, dependency-closure completeness or machine recovery.
"""
import argparse
import ast
from datetime import datetime, timezone
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "ChatGPT/world_model"
sys.path.insert(0, str(PACKAGE.parent))
from world_model.provenance import snapshot_source
from world_model.safe_io import file_identity, load_json, resolve_asset, write_new_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if args.report.exists():
        parser.error("Evidence exists; choose a fresh version")
    errors = []
    counts = {"source_references_checked": 0, "configuration_references_checked": 0,
              "python_files_parsed": 0, "local_links_checked": 0}

    def require(condition, description):
        if not condition:
            errors.append(description)

    def check_identity(path, row):
        require(file_identity(path) == {"sha256": row["sha256"], "bytes": row["bytes"]},
                f"Identity differs: {path}")

    latest = load_json(PACKAGE / "evidence/contract_tests_v7.json")
    require(latest["passed"] is True and latest["tests_run"] == 35, "Latest tests are not 35 passing methods")
    require(not any(latest[k] for k in ("failures", "errors", "skipped", "changed_during_run")),
            "Latest test run contains a failure, skip or changed dependency")
    sources = sorted(p.relative_to(PACKAGE).as_posix() for p in PACKAGE.rglob("*.py")
                     if "source_store" not in p.parts)
    configs = sorted(p.relative_to(PACKAGE).as_posix() for p in (PACKAGE / "profiles").glob("*.json"))
    require(sources == sorted(row["path"] for row in latest["code_identity"]),
            "Current source set differs from tested source set")
    require(configs == sorted(row["path"] for row in latest["input_identity"]),
            "Current profile set differs from tested profile set")
    for row in latest["code_identity"] + latest["input_identity"]:
        check_identity(resolve_asset(PACKAGE, row["path"]), row)
        check_identity(resolve_asset(PACKAGE, row["stored"]), row)

    reports = sorted((PACKAGE / "evidence").glob("contract_tests_v*.json"))
    reports += sorted((PACKAGE / "evidence").glob("baseline_build_v*.json"))
    for report in reports:
        document = load_json(report)
        for row in document.get("code_identity", []):
            stored = row.get("stored", f"evidence/source_store/{row['sha256'][:2]}/{row['sha256']}.py")
            check_identity(resolve_asset(PACKAGE, stored), row)
            counts["source_references_checked"] += 1
        for row in document.get("input_identity", []):
            check_identity(resolve_asset(PACKAGE, row["stored"]), row)
            counts["configuration_references_checked"] += 1
    recovered = load_json(PACKAGE / "evidence/source_recovery_v1.json")
    require(recovered["passed"] is True and not recovered["missing"] and len(recovered["sources"]) == 28,
            "Historical source recovery is incomplete")

    catalog_path = PACKAGE / "baselines/cearoi_p0_v2.json"
    catalog = load_json(catalog_path)
    build = load_json(PACKAGE / "evidence/baseline_build_v2.json")
    reader = load_json(PACKAGE / "evidence/baseline_verification_v2.json")
    check_identity(catalog_path, build["catalog_identity"])
    require(build["passed"] is True and not build["errors"] and build["assets_recorded"] == 103,
            "Baseline build is incomplete")
    require(len(build["original_hash_checks"]) == 52 and len(set(build["original_hash_checks"])) == 52,
            "Original-hash comparison count differs")
    require(reader["verified"] is True and len(reader["observations"]) == 103,
            "Saved reader evidence is incomplete")
    require(reader["catalog_id"] == catalog["catalog_id"] and reader["world_id"] == catalog["world_id"],
            "Reader and catalogue identity differ")
    observations = {row["asset_id"]: row for row in reader["observations"]}
    require(len(observations) == 103, "Reader contains duplicate asset IDs")
    for row in catalog["assets"]:
        actual = observations.get(row["asset_id"], {})
        require(actual.get("verified") is True and actual.get("sha256") == row["sha256"]
                and actual.get("bytes") == row["bytes"], f"Reader identity differs: {row['asset_id']}")
    states = {row["bundle_id"]: row["state"] for row in catalog["bundles"]}
    require(states == {"terrain-f80-f81": "candidate_baseline", "climate-r71-v16": "adopted_reference",
                       "terrain-installed-repairs": "installed_code"}, "Baseline approval states changed")

    for path in sorted(PACKAGE.rglob("*.py")) + [Path(__file__)]:
        ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
        counts["python_files_parsed"] += 1
    documents = [ROOT / "README.md", PACKAGE / "README.md", PACKAGE / "INTERFACES.md", PACKAGE / "HANDOFF.md"]
    documents += [ROOT / "ChatGPT/project_repository_20261009" / name for name in ("CODE_MAP.md", "MODELS.md")]
    documents += [ROOT / "ChatGPT/model_update_review_20261009" / name
                  for name in ("REVIEW_AND_PLAN.md", "PRIORITIES.md", "TEST_MATRIX.md")]
    for document in documents:
        for target in re.findall(r"\]\(<([^>]+)>\)", document.read_text(encoding="utf-8")):
            if not target.startswith("C:/"):
                continue
            match = re.fullmatch(r"(.*?)(?::(\d+))?", target)
            path, line = Path(match[1]), match[2]
            require(path.is_file(), f"Missing local link: {document}: {target}")
            if path.is_file() and line:
                require(1 <= int(line) <= len(path.read_text(encoding="utf-8-sig").splitlines()),
                        f"Invalid line link: {document}: {target}")
            counts["local_links_checked"] += 1
    tool = snapshot_source(Path(__file__), PACKAGE / "evidence/source_store")
    tool["path"] = Path(__file__).resolve().relative_to(ROOT).as_posix()
    tool["stored"] = Path(tool["stored"]).relative_to(ROOT).as_posix()
    result = {"schema": "foundation-delivery-verification-v1", "written_utc": datetime.now(timezone.utc).isoformat(),
              "passed": not errors, "errors": errors, **counts, "tests_run": latest["tests_run"],
              "recovered_source_versions": len(recovered["sources"]), "baseline_assets": len(catalog["assets"]),
              "original_hash_comparisons": len(build["original_hash_checks"]), "verification_source": tool,
              "scope": "Saved evidence/source/link consistency; numerical model and reboot acceptance remain open"}
    write_new_json(args.report, result)
    print(result)
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
