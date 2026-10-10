"""Cëaroi-only legacy adapter: create a bounded read-only baseline catalogue.

World-specific paths belong here/profile data, never in world_model numerical
contracts. F80/F81 and the R71 freeze select inputs explicitly; a newer filename
is not a selection rule. Preserve mismatch evidence and refuse to issue a valid
catalogue when original hashes disagree. Creates only new metadata files.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import platform
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from world_model.catalog import Catalog
from world_model.contracts import ContractError, WorldSpec, exact_keys
from world_model.legacy_identity import resolve_code_identity
from world_model.safe_io import array_headers, file_identity, load_json, resolve_asset, write_new_json

RF = "v3_new_world/modeling/intermediates/rf1/"
SCRIPTS = "v3_new_world/modeling/scripts/"
PROFILES = "ChatGPT/world_model/profiles/"
TERRAIN_TAGS = {
    "ela_tarem": "20261001_c2", "lp": "20261001_c2", "arisca_ulthwain": "20261001_c2",
    "alturasia": "20261001_c2", "kal_torith": "20261001_c2", "karas_guran": "20261001_r2",
    "kethara": "20261001_r2", "kal_ushar": "20261001_c1", "maris": "20261001_c1",
    "sironia": "20260929_r1", "polnaria": "20260929_v1", "farhold_group": "20261001_v2",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asset-root", type=Path, required=True)
    parser.add_argument("--catalog-out", type=Path, required=True)
    parser.add_argument("--report-out", type=Path, required=True)
    parser.add_argument("--max-payload-bytes", type=int, required=True)
    parser.add_argument("--legacy-resolutions", type=Path, required=True)
    args = parser.parse_args()
    if args.catalog_out.exists() or args.report_out.exists():
        parser.error("Output already exists; choose a fresh version, never overwrite evidence")
    if args.catalog_out.resolve() == args.report_out.resolve():
        parser.error("Catalogue and report require separate paths")
    root = args.asset_root.resolve(strict=True)
    started = time.perf_counter()
    assets, errors, original_hash_checks = [], [], []
    resolutions_doc = load_json(args.legacy_resolutions)
    exact_keys(resolutions_doc, {"schema", "_meta", "world_id", "resolutions"}, "legacy_resolutions")
    if resolutions_doc["schema"] != "legacy-code-resolutions-v1" or resolutions_doc["world_id"] != "cearoi":
        raise ContractError("Unsupported legacy identity resolution profile")
    resolutions = resolutions_doc["resolutions"]
    if not isinstance(resolutions, dict):
        raise ContractError("Legacy resolutions must be an object")
    identity_resolutions = []

    def record(asset_id, path, role, status, authority, expected=None):
        try:
            source = resolve_asset(root, path)
            identity = file_identity(source)
            if expected:
                for key in ("sha256", "bytes"):
                    if key in expected and identity[key] != expected[key]:
                        raise ContractError(f"Original {key} mismatch: observed={identity[key]}, recorded={expected[key]}")
                original_hash_checks.append(asset_id)
            headers = array_headers(source, max_payload_bytes=args.max_payload_bytes) if source.suffix in {".npy", ".npz"} else []
            assets.append({"asset_id": asset_id, "path": path, "role": role, "status": status,
                           **identity, "authority": authority, "array_headers": headers})
            return asset_id
        except (OSError, ValueError, RuntimeError) as exc:
            errors.append({"asset_id": asset_id, "path": path, "reason": str(exc)})
            return asset_id

    record("world.profile", PROFILES + "cearoi_v1.json", "world_profile", "validated", ["Author direction 2026-10-09; R53"])
    record("world.policy", PROFILES + "cearoi_policy_v1.json", "world_policy", "validated", ["R23/R108/R135/R139/R145/R147"])
    WorldSpec.from_dict(load_json(resolve_asset(root, PROFILES + "cearoi_v1.json")))
    authority_paths = [
        "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md", "CEAROI_S13_HANDOFF_2026-10-06.md",
        "AUTHOR_RULINGS_2026-09-22_R53.md", "AUTHOR_RULINGS_2026-09-22_R69.md",
        "AUTHOR_RULINGS_2026-09-22_R71.md", "AUTHOR_RULINGS_2026-09-23_R73.md",
        "AUTHOR_RULINGS_2026-10-02_R120.md", "AUTHOR_RULINGS_2026-10-05_R135.md",
        "AUTHOR_RULINGS_2026-10-05_R136.md", "AUTHOR_RULINGS_2026-10-06_R139.md",
        "AUTHOR_RULINGS_2026-10-06_R145.md", "AUTHOR_RULINGS_2026-10-07_R147.md",
    ]
    for index, path in enumerate(authority_paths):
        record(f"authority.{index:02}", path, "authority", "historical", ["Effective sections cited by bundle/profile; preserve complete source"])

    terrain_selected, terrain_deps = {}, ["world.profile", "world.policy", "authority.00", "authority.01"]
    for slug, tag in TERRAIN_TAGS.items():
        generation = f"drainage_integrity_{tag}_{slug}"
        path = RF + generation + f"/{slug}_elev_integrity.npy"
        prov_path = RF + generation + "/PROVENANCE.json"
        try:
            prov = load_json(resolve_asset(root, prov_path))
            matches = [o for o in prov["outputs"] if o["path"] == path]
            if len(matches) != 1:
                raise ContractError("Exactly one original output hash is required")
            expected = matches[0]
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append({"asset_id": "terrain." + slug, "path": prov_path, "reason": str(exc)})
            continue
        asset = record("terrain." + slug, path, "terrain_surface", "candidate", ["S12 audit F80" if slug != "farhold_group" else "S12 audit F81"], expected)
        terrain_selected["surface." + slug] = asset
        terrain_deps.append(record("provenance." + slug, prov_path, "legacy_provenance", "historical", ["R73 generation provenance"]))
        if slug == "polnaria":
            registration = RF + "polnaria_20260918_v4/fit2/polnaria_fit.json"
        elif slug == "farhold_group":
            registration = RF + "world_island_frames_20261001_v1/farhold_group/frame.json"
        else:
            registration = RF + f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json"
        terrain_deps.append(record("registration." + slug, registration, "legacy_registration", "validated", ["Existing S12 sheet geometry adapter; migration/readback proof remains P2/P3"]))

    freeze_path = RF + "climate_stage_freeze_20260922_v16.json"
    freeze = load_json(resolve_asset(root, freeze_path))
    record("r71.freeze", freeze_path, "legacy_freeze", "approved", ["R71 adopted release; R72 freeze v16"])
    record("r71.scenario", "v3_new_world/modeling/releases/R71/scenario_r71_replay_v1.json", "legacy_scenario", "approved", ["R72 M1; R71 replay record"])
    resolution_path = args.legacy_resolutions.resolve().relative_to(root).as_posix()
    record("legacy.resolutions", resolution_path, "legacy_resolution", "validated", ["E003; explicit identity mapping"])
    record("legacy.errata", "v3_new_world/modeling/registry/PROVENANCE_ERRATA.json", "legacy_errata", "historical", ["R73; E003"])
    climate_selected, climate_deps = {}, ["r71.freeze", "r71.scenario", "authority.04", "legacy.resolutions", "legacy.errata"]
    code_selected = {}
    for entry in freeze["entries"]:
        asset_id = "r71." + entry["name"]
        is_code = entry["path"].endswith(".py")
        source_path = entry["path"]
        if entry["name"] in resolutions:
            resolution = resolve_code_identity(entry, resolutions[entry["name"]], root)
            identity_resolutions.append(resolution)
            source_path = resolution["preserved_path"]
            working_id = "installed." + entry["name"]
            record(working_id, entry["path"], "installed_code", "installed", ["Documented working version; E003"],
                   {"sha256": resolution["current_sha256"]})
            code_selected[entry["name"]] = working_id
        record(asset_id, source_path, "legacy_code" if is_code else "legacy_climate_field",
               entry["status"], ["R71 freeze v16; original entry status retained"], {"sha256": entry["sha256"]})
        if is_code:
            climate_deps.append(asset_id)
        else:
            climate_selected[entry["name"]] = asset_id

    installed = ["l3_uplift_field_v25.py", "l3_mountain_lem_v43.py", "l3_seam_grade_v7.py",
                 "l3_glacial_v10.py", "l3_plains_stage_v9.py", "l3_mountain_interiors_v11.py",
                 "l3_fjord_extension_v1.py", "c1_terrain_routing_qa_v4.py", "c1_s13_moat_check_v1.py"]
    if set(resolutions) != {r["entry_name"] for r in identity_resolutions}:
        raise ContractError("Unused or unverified legacy identity resolution")
    for name in installed:
        asset_id = "installed." + Path(name).stem
        record(asset_id, SCRIPTS + name, "installed_code", "installed", ["October 9 source review; complete-chain acceptance pending"])
        code_selected[Path(name).stem] = asset_id
    doc = {"schema": "baseline-catalog-v1", "_meta": "build_cearoi_baseline_v2; read-only baseline selection, 2026-10-09",
           "catalog_id": "cearoi-p0-baseline-v1", "world_id": "cearoi", "world_profile_asset_id": "world.profile",
           "assets": assets, "bundles": [
               {"bundle_id": "terrain-f80-f81", "state": "candidate_baseline", "authority": ["S12 audit F80/F81; S13 handoff"],
                "selected": terrain_selected, "dependencies": terrain_deps},
               {"bundle_id": "climate-r71-v16", "state": "adopted_reference", "authority": ["R71-2; R72 v16"],
                "selected": climate_selected, "dependencies": climate_deps},
               {"bundle_id": "terrain-installed-repairs", "state": "installed_code", "authority": ["Source installation status, not terrain approval"],
                "selected": code_selected, "dependencies": ["world.policy"]}],
           "limitations": [
               "Terrain candidate and adopted climate reference have different geography; they are not a matched production release.",
               "Installed source selection is a migration reference; the old medium chain still selects earlier producers.",
               "Array-header and original-byte checks do not prove numerical finiteness, drainage, final fjord beds, visual acceptance or hardware health.",
               "Legacy masks, full input/code closures and native pass-1 hydrology are preserved in their original provenance/freeze records; their complete portable field bindings remain pending.",
               "World-profile values are intended migrated inputs; legacy kernels do not yet consume the profile. Orbit/calibration values remain in the pinned R71 scenario.",
               "Grid/field contracts are implemented, but legacy coordinate/mask adapters and import/approval/terrain generation are P2 work."]}
    try:
        if not errors:
            Catalog.from_dict(doc)
    except (ValueError, TypeError) as exc:
        errors.append({"asset_id": "catalog.schema", "reason": str(exc)})
    if not errors:
        write_new_json(args.catalog_out, doc)
    code_paths = sorted(Path(__file__).resolve().parents[1].glob("*.py")) + [Path(__file__).resolve()]
    report = {"schema": "p0-baseline-build-report-v1", "_meta": "Cëaroi legacy baseline adapter; metadata only; no model run",
              "written_utc": datetime.now(timezone.utc).isoformat(), "passed": not errors, "errors": errors,
              "assets_recorded": len(assets), "bytes_hashed": sum(a["bytes"] for a in assets),
              "original_hash_checks": original_hash_checks, "identity_resolutions": identity_resolutions,
              "seconds": time.perf_counter() - started,
              "catalog_identity": file_identity(args.catalog_out) if not errors else None,
              "code_identity": [{"path": p.relative_to(root).as_posix(), **file_identity(p)} for p in code_paths],
              "command": sys.argv, "python": sys.version, "platform": platform.platform(),
              "source_git_commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=True).stdout.strip(),
              "scope": "12 candidate surfaces, R71 freeze entries and installed repair sources; no production acceptance"}
    write_new_json(args.report_out, report)
    print(f"passed={report['passed']} assets={len(assets)} original_hash_checks={len(original_hash_checks)} "
          f"bytes_hashed={report['bytes_hashed']} seconds={report['seconds']:.2f}")
    for error in errors:
        print(error)
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())


