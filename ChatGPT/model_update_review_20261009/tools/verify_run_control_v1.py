"""Check explicit saved run-control evidence, current source and typed bindings.

This is a delivery-consistency check, not a numerical model test, another bulk
payload hash run or proof of machine-reboot recovery. Historical failures stay.
"""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "ChatGPT/world_model"
sys.path.insert(0, str(PACKAGE.parent))
from world_model.completion import StageContract, validate_completion
from world_model.contracts import FieldSpec, GridSpec, WorldSpec
from world_model.provenance import snapshot_source
from world_model.safe_io import file_identity, load_json, resolve_asset, write_new_json
from world_model.supervisor import verify_dependencies


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tests", type=Path, required=True)
    parser.add_argument("--bindings-job", type=Path, required=True)
    parser.add_argument("--expected-tests", type=int, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if args.report.exists():
        parser.error("Evidence exists; choose a fresh version")
    if args.expected_tests <= 0:
        parser.error("Expected test count must be positive")
    errors, evidence_identities = [], []
    counts = {"source_references_checked": 0, "configuration_references_checked": 0,
              "python_files_parsed": 0, "local_links_checked": 0, "field_contracts_checked": 0,
              "cold_ledger_members_checked": 0, "synthetic_inputs_checked": 0}

    def require(condition, description):
        if not condition:
            errors.append(description)

    def check_identity(path, row):
        require(file_identity(path) == {"sha256": row["sha256"], "bytes": row["bytes"]},
                f"Identity differs: {path}")

    def read_evidence(path):
        doc = load_json(path)
        evidence_identities.append({"path": path.resolve().relative_to(ROOT).as_posix(), **file_identity(path)})
        return doc

    def guarded(label, action):
        try:
            action()
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append(f"{label}: {type(exc).__name__}: {exc}")

    latest = read_evidence(args.tests)
    require(latest["passed"] is True and latest["tests_run"] == args.expected_tests, "Latest tests did not pass expected count")
    require(not any(latest[k] for k in ("failures", "errors", "skipped", "changed_during_run")),
            "Latest tests contain failures, skips or mutation")
    sources = sorted(p.relative_to(PACKAGE).as_posix() for p in PACKAGE.rglob("*.py") if "source_store" not in p.parts)
    configs = sorted(p.relative_to(PACKAGE).as_posix() for p in (PACKAGE / "profiles").glob("*.json"))
    require(sources == sorted(r["path"] for r in latest["code_identity"]), "Current source set differs from tested set")
    require(configs == sorted(r["path"] for r in latest["input_identity"]), "Current profile set differs from tested set")
    for row in latest["code_identity"] + latest["input_identity"]:
        guarded(row["path"], lambda r=row: check_identity(resolve_asset(PACKAGE, r["path"]), r))
    for observation in latest["observations"]:
        for name, row in observation.get("synthetic_inputs", {}).items():
            raw = row["content"].encode("utf-8")
            require(len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"],
                    f"Synthetic input bytes differ: {observation['case']}: {name}")
            counts["synthetic_inputs_checked"] += 1

    reports = sorted((PACKAGE / "evidence").glob("contract_tests_v*.json"))
    reports += sorted((PACKAGE / "evidence").glob("baseline_build_v*.json"))
    reports += sorted((PACKAGE / "evidence").glob("legacy_bindings*.json"))
    reports += sorted((PACKAGE / "evidence/jobs").glob("*/artifacts/bindings.json"))
    for report in reports:
        def check_snapshots(path=report):
            document = read_evidence(path)
            for key, count, suffix in (("code_identity", "source_references_checked", ".py"),
                                       ("input_identity", "configuration_references_checked", ".json")):
                for row in document.get(key, []):
                    stored = row.get("stored", f"evidence/source_store/{row['sha256'][:2]}/{row['sha256']}{suffix}")
                    check_identity(resolve_asset(PACKAGE, stored), row)
                    counts[count] += 1
        guarded(str(report), check_snapshots)
    recovery = read_evidence(PACKAGE / "evidence/source_recovery_v1.json")
    require(recovery["passed"] is True and not recovery["missing"] and len(recovery["sources"]) == 28,
            "Historical intermediate-source recovery is incomplete")

    catalog_path = PACKAGE / "baselines/cearoi_p0_v2.json"
    catalog = read_evidence(catalog_path)
    build = read_evidence(PACKAGE / "evidence/baseline_build_v2.json")
    reader = read_evidence(PACKAGE / "evidence/baseline_verification_v2.json")
    check_identity(catalog_path, build["catalog_identity"])
    require(build["passed"] is True and not build["errors"] and len(catalog["assets"]) == 103
            and len(set(build["original_hash_checks"])) == 52, "Baseline original verification differs")
    require(reader["verified"] is True and len(reader["observations"]) == 103, "Saved baseline reader is incomplete")
    require({r["bundle_id"]: r["state"] for r in catalog["bundles"]} == {
        "terrain-f80-f81": "candidate_baseline", "climate-r71-v16": "adopted_reference",
        "terrain-installed-repairs": "installed_code"}, "Baseline authority states changed")
    observed = {r["asset_id"]: r for r in reader["observations"]}
    for row in catalog["assets"]:
        actual = observed.get(row["asset_id"], {})
        require(actual.get("verified") is True and all(actual.get(k) == row[k] for k in ("sha256", "bytes")),
                f"Saved baseline-reader identity differs: {row['asset_id']}")

    job = args.bindings_job.resolve(strict=True)
    snapshot = read_evidence(job / "dependency_snapshot.json")
    contract = StageContract.from_dict(snapshot["contract"])
    start = read_evidence(job / "attempts/001-start.json")
    roots = {"project": ROOT, "runtime": Path(start["argv"][0]).parent}
    supplied = {group: {} for group in ("inputs", "code", "configuration", "geometry", "controls")}
    for row in snapshot["bindings"]:
        supplied[row["group"]][row["id"]] = {"root": row["root"], "path": row["path"]}
    require(verify_dependencies(contract, supplied, roots) == snapshot["bindings"], "Audit declared dependencies changed")
    end = read_evidence(job / "attempts/001-end.json")
    completion = read_evidence(job / "artifacts/completion.json")
    bindings = read_evidence(job / "artifacts/bindings.json")
    verdict = validate_completion(completion, contract, job / "artifacts", max_payload_bytes=16 * 1024 * 1024)
    require(verdict["record_valid"] and verdict["may_advance"] and not verdict["author_accepted"],
            "Saved audit completion is invalid or implies author acceptance")
    require(end["state"] == "COMPUTED" and end["exit_code"] == 0 and end["accounting"]["active_processes"] == 0
            and end["dependency_signature"] == contract.signature and end["reboot_verified"] is False,
            "Audit end/signature/process or recovery record differs")
    require(bindings["references_verified"] is True and bindings["plan_only"] is False and bindings["errors"] == []
            and bindings["full_dependency_closure"] is False, "Audit verification/scope differs")
    profile_row = next(r for r in catalog["assets"] if r["asset_id"] == "world.profile")
    profile = WorldSpec.from_dict(load_json(resolve_asset(ROOT, profile_row["path"])))
    check_identity(resolve_asset(ROOT, profile_row["path"]), profile_row)
    require(bindings["vertical_datum"] == profile.vertical_datum, "Audit datum differs from world profile")
    assets = {r["asset_id"]: r for r in bindings["assets"]}
    require(len(assets) == len(bindings["assets"]) == 184, "Corrected binding asset set differs")
    require(sum(r["bytes"] for r in assets.values()) == bindings["unique_bytes"], "Distinct byte count differs")
    authority_pairs = {(r["asset_id"], r["authority"]) for r in bindings["hash_comparisons"]}
    for aid, asset in assets.items():
        for authority in asset["hash_authorities"]:
            require((aid, authority) in authority_pairs, f"Missing recorded authority comparison: {aid}: {authority}")
    for aid, authority in authority_pairs:
        require(aid in assets and authority in assets[aid]["hash_authorities"], f"Unknown recorded authority: {aid}: {authority}")
    require(len(bindings["terrain"]) == 12 and len(bindings["pass1"]) == 13, "Terrain/pass-1 set differs")
    check_identity(catalog_path, bindings["baseline_identity"])
    ledger_path = ROOT / "v3_new_world/modeling/registry/COLD_MOVE_LEDGER_20261003.json"
    check_identity(ledger_path, bindings["ledger_identity"])
    ledger = load_json(ledger_path)
    cold_hashes = {}
    for entry in ledger["entries"].values():
        if entry.get("status") == "moved":
            for relative, sha in entry["sha256"].items():
                cold_hashes[str(Path(entry["dst"]) / relative).casefold()] = sha
    for row in assets.values():
        if row["root"] == "rf1_cold":
            actual_path = str(Path("F:/Cearoi_archive/rf1_cold") / row["path"]).casefold()
            require(cold_hashes.get(actual_path) == row["sha256"] and "cold_move_ledger" in row["hash_authorities"],
                    f"Cold relocation identity differs: {row['original_path']}")
            counts["cold_ledger_members_checked"] += 1
    for slug, terrain in bindings["terrain"].items():
        def check_fields(t=terrain, name=slug):
            gd = t["grid"]
            grid = GridSpec(**{**gd, "shape": tuple(gd["shape"])})
            headers = {r["member"]: r for r in assets[t["partition"]]["array_headers"]}
            selected_headers = [headers["cls"], headers["lake_id"], assets[t["surface"]]["array_headers"][0]]
            require(len(t["field_contracts"]) == 3, f"Field count differs: {name}")
            for row, header in zip(t["field_contracts"], selected_headers, strict=True):
                field = FieldSpec(**row)
                field.validate_header(header, grid)
                require(field.mask_asset_id == t["partition"], f"Mask binding differs: {name}")
                require(field.vertical_datum == (profile.vertical_datum if field.quantity == "surface_elevation" else None),
                        f"Field datum differs: {name}: {field.field_id}")
                counts["field_contracts_checked"] += 1
            floor = assets[t["implicit_inputs"]["routing_floor"]]
            require("l8_routing_20260924_v16_p2d_" in floor["original_path"] and floor["status"] == "experiment",
                    f"Experimental routing-floor authority differs: {name}")
            for aid in [t["provenance"], gd["registration_asset_id"], *t["recorded_inputs"], *t["recorded_code"],
                        *t["implicit_inputs"].values()]:
                require(aid in assets, f"Dangling terrain binding: {name}: {aid}")
        guarded(f"Typed fields {slug}", check_fields)
    for generation, native in bindings["pass1"].items():
        require(native["state"] == "adopted_historical_reference", f"Pass-1 authority differs: {generation}")
        for aid in [native["summary_reference"], native["provenance"], *native["recorded_inputs"],
                    *native["recorded_code"], *native["outputs"]]:
            require(aid in assets, f"Dangling pass-1 binding: {generation}: {aid}")
    for row in bindings["code_identity"]:
        check_identity(resolve_asset(PACKAGE, row["path"]), row)

    for path in sorted(PACKAGE.rglob("*.py")) + [Path(__file__)]:
        guarded(f"Parse {path}", lambda p=path: ast.parse(p.read_text(encoding="utf-8-sig"), filename=str(p)))
        counts["python_files_parsed"] += 1
    documents = [ROOT / "README.md"] + sorted(PACKAGE.glob("*.md"))
    documents += [ROOT / "ChatGPT/project_repository_20261009" / n for n in ("CODE_MAP.md", "MODELS.md")]
    documents += [ROOT / "ChatGPT/model_update_review_20261009" / n for n in ("REVIEW_AND_PLAN.md", "PRIORITIES.md", "TEST_MATRIX.md")]
    for document in documents:
        for target in re.findall(r"\]\(<([^>]+)>\)", document.read_text(encoding="utf-8")):
            if not target.startswith("C:/"):
                continue
            match = re.fullmatch(r"(.*?)(?::(\d+))?", target)
            path, line = Path(match[1]), match[2]
            require(path.is_file(), f"Missing local link: {document}: {target}")
            if path.is_file() and line:
                require(1 <= int(line) <= len(path.read_text(encoding="utf-8-sig").splitlines()), f"Bad line link: {target}")
            counts["local_links_checked"] += 1
    tool = snapshot_source(Path(__file__), PACKAGE / "evidence/source_store")
    tool["path"] = Path(__file__).resolve().relative_to(ROOT).as_posix()
    tool["stored"] = Path(tool["stored"]).relative_to(ROOT).as_posix()
    result = {"schema": "run-control-delivery-verification-v1", "written_utc": datetime.now(timezone.utc).isoformat(),
              "passed": not errors, "errors": errors, **counts, "tests_run": latest["tests_run"],
              "baseline_assets": len(catalog["assets"]), "binding_assets": len(assets),
              "binding_bytes": bindings["unique_bytes"], "authority_comparisons": len(bindings["hash_comparisons"]),
              "verification_source": tool, "evidence_identities": evidence_identities,
              "scope": "Saved evidence/source/metadata/link consistency; no new bulk array hashing, scientific adoption or reboot acceptance"}
    write_new_json(args.report, result)
    print({k: v for k, v in result.items() if k not in {"evidence_identities", "verification_source"}})
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
