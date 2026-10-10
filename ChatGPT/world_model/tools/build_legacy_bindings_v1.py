"""Cëaroi-only relocation-aware masks/pass-1 dependency inventory.

Read exact baseline/provenance and the authorized cold-move ledger. Never pick a
newer generation or copy a large dataset. Recorded closures are not assumed to
cover implicit reads; source-derived additions are explicitly marked separately.
"""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import sys
import time

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE.parent))
from world_model.contracts import ContractError, FieldSpec, GridSpec, WorldSpec
from world_model.provenance import snapshot_source
from world_model.safe_io import array_headers, file_identity, load_json, relative_asset_path, resolve_asset, write_new_json

RF = "v3_new_world/modeling/intermediates/rf1/"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--cold-root", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--max-payload-bytes", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--plan-only", action="store_true")
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Inventory exists; choose a fresh version")
    roots = {"project": args.project_root.resolve(strict=True), "rf1_cold": args.cold_root.resolve(strict=True)}
    started = time.monotonic()
    code_identity = []
    for source in sorted(PACKAGE.glob("*.py")) + [Path(__file__)]:
        row = snapshot_source(source, PACKAGE / "evidence/source_store")
        row["path"] = source.relative_to(PACKAGE).as_posix()
        row["stored"] = Path(row["stored"]).relative_to(PACKAGE).as_posix()
        code_identity.append(row)
    ledger, baseline = load_json(args.ledger), load_json(args.baseline)
    if ledger["schema"] != "cearoi_cold_move_ledger_v2" or baseline["world_id"] != "cearoi":
        raise ContractError("Expected Cëaroi preserved ledger and baseline")
    assets, errors, compared, cache = [], [], [], {}
    total_bytes = 0

    def locate(original):
        relative_asset_path(original)
        live = roots["project"] / original
        if live.is_file():
            return "project", original, resolve_asset(roots["project"], original), None
        candidates = []
        for old_absolute, entry in ledger["entries"].items():
            if entry.get("status") != "moved":
                continue
            old = Path(old_absolute)
            try:
                old_relative = old.relative_to(roots["project"]).as_posix()
                remainder = Path(original).relative_to(Path(old_relative)).as_posix()
            except ValueError:
                continue
            destination = Path(entry["dst"]).resolve(strict=True)
            if not destination.is_relative_to(roots["rf1_cold"]):
                raise ContractError("Ledger destination is outside the explicitly supplied cold root")
            path = (destination.relative_to(roots["rf1_cold"]) / remainder).as_posix()
            candidates.append((len(old_relative), path, entry["sha256"].get(remainder)))
        if not candidates:
            raise ContractError(f"No existing asset or authorized relocation: {original}")
        _, relative, cold_sha = max(candidates)
        if cold_sha is None:
            raise ContractError(f"Cold ledger lacks exact member hash: {original}")
        return "rf1_cold", relative, resolve_asset(roots["rf1_cold"], relative), cold_sha

    def record(original, role, status, expected=None):
        nonlocal total_bytes
        try:
            root_id, relative, path, cold_sha = locate(original)
            key = (root_id, relative)
            if key not in cache:
                observed = {"bytes": path.stat().st_size, "sha256": None} if args.plan_only else file_identity(path)
                total_bytes += observed["bytes"]
                headers = [] if args.plan_only or path.suffix not in {".npz", ".npy"} else array_headers(path, max_payload_bytes=args.max_payload_bytes)
                asset_id = "asset." + hashlib.sha256(original.encode("utf-8")).hexdigest()[:20]
                row = {"asset_id": asset_id, "root": root_id, "path": relative, "original_path": original,
                       "role": role, "status": status, **observed, "array_headers": headers,
                       "hash_authorities": []}
                cache[key] = row
                assets.append(row)
            row = cache[key]
            if not args.plan_only:
                for authority, wanted in (("cold_move_ledger", {"sha256": cold_sha} if cold_sha else None),
                                          ("original_provenance", expected)):
                    if wanted:
                        for field in ("sha256", "bytes"):
                            if field in wanted and row[field] != wanted[field]:
                                raise ContractError(f"{authority} {field} differs: {original}")
                        if authority not in row["hash_authorities"]:
                            row["hash_authorities"].append(authority)
                        compared.append({"asset_id": row["asset_id"], "authority": authority})
            return row["asset_id"]
        except (OSError, ValueError, RuntimeError, KeyError) as exc:
            errors.append({"original_path": original, "role": role, "reason": str(exc)})
            return None

    def read_original(original):
        return load_json(locate(original)[2])

    def producer_sources(provenance):
        return [record(row["stored"], "preserved_original_code", "historical", row)
                for row in [provenance["code"]["producer"]] + provenance["code"]["closure"]]

    def input_sources(provenance):
        rows = [part for row in provenance["inputs"] for part in row.get("files", [row])]
        return [record(row["path"], "recorded_input", "historical", row)
                for row in rows if "sha256" in row]

    by_id = {row["asset_id"]: row for row in baseline["assets"]}
    profile_source = by_id["world.profile"]
    profile_id = record(profile_source["path"], "world_profile", "validated", profile_source)
    world = WorldSpec.from_dict(read_original(profile_source["path"]))
    if world.world_id != baseline["world_id"] or profile_id is None:
        raise ContractError("Central world profile does not match the selected baseline")
    terrain_selection = next(row for row in baseline["bundles"] if row["bundle_id"] == "terrain-f80-f81")["selected"]
    terrain = {}
    for logical, asset_id in terrain_selection.items():
        slug = logical.removeprefix("surface.")
        source = by_id[asset_id]
        generation_dir = str(Path(source["path"]).parent).replace("\\", "/")
        provenance_path = generation_dir + "/PROVENANCE.json"
        prov = read_original(provenance_path)
        parameters = prov["parameters"]
        partition = RF + parameters["partition"] + f"/{slug}_partition.npz"
        producer = Path(prov["code"]["producer"]["path"]).name
        if producer not in {"l3_drainage_integrity_v3.py", "l3_drainage_integrity_v4.py", "l3_drainage_integrity_v5.py"}:
            errors.append({"original_path": provenance_path, "role": "producer_variant", "reason": f"Unreviewed integrity producer: {producer}"})
            continue
        h13_dir = RF + {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(slug, "heights_v13_20260920_v3")
        if "h13" in parameters:
            h13_dir = (roots["project"] / prov["run"]["cwd"] / parameters["h13"]).resolve().relative_to(roots["project"]).as_posix()
        partition_id = record(partition, "integrity_partition_mask", "candidate")
        surface_id = record(source["path"], "candidate_surface", "candidate", source)
        terrain[slug] = {"surface": surface_id, "partition": partition_id,
                         "provenance": record(provenance_path, "terrain_provenance", "historical"),
                         "recorded_inputs": input_sources(prov), "recorded_code": producer_sources(prov),
                         "implicit_inputs": {
                             "record_protect": record(h13_dir + f"/{slug}_elev_v13_aux.npz", "implicit_protection_bits", "historical"),
                             "routing_floor": record(RF + f"l8_routing_20260924_v16_p2d_{slug}/{slug}_l8.npz", "implicit_experimental_pass2_routing", "experiment"),
                             "registration": record(by_id["registration." + slug]["path"], "native_registration", "validated", by_id["registration." + slug])},
                         "implicit_read_authority": f"Preserved {producer}: partition, protection bits, pass-2 dest_kind/rcv and geometry; see migration note",
                         "mask_semantics": {"water": "cls in {0,1,2} OR lake_id > 0", "land": "NOT water AND cls != 3",
                                            "authored_channel": "cls == 3"}, "field_contracts": []}
        if slug == "lp":
            terrain[slug]["implicit_inputs"]["crater_outlets"] = record(RF + "heights_v16_20260923_v12/lp_elev_v16.json",
                                                                         "implicit_crater_outlet_geometry", "historical")
        if not args.plan_only and partition_id and surface_id:
            try:
                part_row = next(row for row in assets if row["asset_id"] == partition_id)
                cls = next(row for row in part_row["array_headers"] if row["member"] == "cls")
                lake = next(row for row in part_row["array_headers"] if row["member"] == "lake_id")
                surface = next(row for row in assets if row["asset_id"] == surface_id)["array_headers"][0]
                coordinate = "cearoi-legacy-south-azeq-v1" if slug == "polnaria" else "cearoi-legacy-affine-v1"
                grid = GridSpec("native." + slug, "cearoi", tuple(cls["shape"]), coordinate,
                                terrain[slug]["implicit_inputs"]["registration"], "center")
                fields = [FieldSpec("partition-class." + slug, grid.grid_id, "partition_class", "category_code", None, partition_id, cls["dtype"]),
                          FieldSpec("lake-id." + slug, grid.grid_id, "lake_component_id", "component_id", None, partition_id, lake["dtype"]),
                          FieldSpec("elevation." + slug, grid.grid_id, "surface_elevation", "m", world.vertical_datum, partition_id, surface["dtype"])]
                for field, header in zip(fields, [cls, lake, surface]):
                    field.validate_header(header, grid)
                terrain[slug].update(grid=asdict(grid), field_contracts=[asdict(field) for field in fields])
            except (ValueError, StopIteration) as exc:
                errors.append({"original_path": partition, "role": "mask_field_contract", "reason": str(exc)})
        print(f"{'Planned' if args.plan_only else 'Checked'} terrain bindings: {slug}", flush=True)

    summary_path = RF + "l8_pass1_summary_20260923_v1/summary.json"
    summary = read_original(summary_path)
    summary_id = record(summary_path, "adopted_pass1_summary", "historical")
    pass1 = {}
    for generation in summary["gens"] + ["l8_world_islands_20260923_v1", "l8_water_balance_20260923_v2_a2"]:
        provenance_path = RF + generation + "/PROVENANCE.json"
        try:
            prov = read_original(provenance_path)
            if prov["generation"] != generation:
                raise ContractError("Pass-1 provenance generation differs from its selected path")
            pass1[generation] = {"state": "adopted_historical_reference", "summary_reference": summary_id,
                                 "provenance": record(provenance_path, "pass1_provenance", "historical"),
                                 "recorded_inputs": input_sources(prov), "recorded_code": producer_sources(prov),
                                 "outputs": [record(row["path"], "pass1_output", "approved_reference", row)
                                             for row in prov["outputs"] if Path(row["path"]).suffix in {".npz", ".json", ".md"}],
                                 "parameters": prov["parameters"], "environment": prov["environment"]}
        except (OSError, ValueError, KeyError) as exc:
            errors.append({"original_path": provenance_path, "role": "pass1_selection", "reason": str(exc)})
        print(f"{'Planned' if args.plan_only else 'Checked'} pass-1 reference: {generation}", flush=True)
    report = {"schema": "cearoi-legacy-bindings-v1", "_meta": "Read-only relocation-aware inventory; no model run or new acceptance",
              "written_utc": datetime.now(timezone.utc).isoformat(), "world_id": "cearoi", "plan_only": args.plan_only,
              "references_verified": not args.plan_only and not errors, "errors": errors, "assets": assets,
              "roots_required": sorted(roots), "terrain": terrain, "pass1": pass1, "hash_comparisons": compared,
              "world_profile_asset": profile_id, "vertical_datum": world.vertical_datum,
              "unique_bytes": total_bytes, "seconds": time.monotonic() - started,
              "baseline_identity": file_identity(args.baseline), "ledger_identity": file_identity(args.ledger),
              "code_identity": code_identity, "command": sys.argv, "full_dependency_closure": False,
              "limitations": ["Immediate recorded and named implicit terrain reads only; full recursive data/source closure remains pending.",
                              "Registered coordinate adapters are declarations; migrated geometry functions have not yet been implemented.",
                              "Pass-1 refers to older geography. The candidate terrain integrity step actually consumed experimental pass-2 routing.",
                              "Native phase/vector hydrology field schemas/units remain to be bound. World-island pass-1 output is summary JSON, not a native flow grid.",
                              "F: assets remain in place. Only small source snapshots and this metadata are written."]}
    write_new_json(args.out, report)
    print({k: report[k] for k in ("references_verified", "plan_only", "unique_bytes", "seconds", "full_dependency_closure")})
    print(f"assets={len(assets)} terrain={len(terrain)} pass1={len(pass1)} errors={len(errors)}")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
