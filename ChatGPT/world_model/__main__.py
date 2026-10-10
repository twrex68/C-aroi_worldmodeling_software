"""Read-only validation CLI. Explicit roots and limits; no model execution."""
import argparse
import json
from pathlib import Path
import sys

from .catalog import Catalog, verify_catalog
from .contracts import WorldSpec
from .completion import StageContract, validate_completion
from .safe_io import load_json, write_new_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    world = sub.add_parser("check-world")
    world.add_argument("profile", type=Path)
    catalog = sub.add_parser("verify-catalog")
    catalog.add_argument("catalog", type=Path)
    catalog.add_argument("--asset-root", type=Path, required=True)
    catalog.add_argument("--max-payload-bytes", type=int, required=True)
    catalog.add_argument("--report", type=Path)
    completion = sub.add_parser("check-completion")
    completion.add_argument("record", type=Path)
    completion.add_argument("--contract", type=Path, required=True)
    completion.add_argument("--artifact-root", type=Path, required=True)
    completion.add_argument("--max-payload-bytes", type=int, required=True)
    args = parser.parse_args()
    try:
        if args.command == "check-world":
            spec = WorldSpec.from_dict(load_json(args.profile))
            result = {"valid": True, "world_id": spec.world_id, "scope": "profile contract only"}
        elif args.command == "verify-catalog":
            spec = Catalog.from_dict(load_json(args.catalog))
            result = verify_catalog(spec, args.asset_root, max_payload_bytes=args.max_payload_bytes)
            if args.report:
                write_new_json(args.report, result)
        else:
            contract = StageContract.from_dict(load_json(args.contract))
            result = validate_completion(load_json(args.record), contract, args.artifact_root,
                                         max_payload_bytes=args.max_payload_bytes)
        shown = result
        if args.command == "verify-catalog" and args.report:
            shown = {"verified": result["verified"], "catalog_id": result["catalog_id"],
                     "assets_checked": len(result["observations"]), "errors": result["errors"],
                     "production_ready": result["production_ready"], "report": str(args.report)}
        print(json.dumps(shown, ensure_ascii=False))
        return 0 if result.get("verified", result.get("valid", result.get("may_advance", False))) else 1
    except (OSError, ValueError, RuntimeError) as exc:
        print(json.dumps({"valid": False, "reason": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
