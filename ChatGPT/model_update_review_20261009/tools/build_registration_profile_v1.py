"""Pin small historical registration references; never discover newest frames."""
import argparse
from datetime import datetime,timezone
from pathlib import Path
import sys

PACKAGE = Path(__file__).resolve().parents[2]/"world_model"
sys.path.insert(0,str(PACKAGE.parent))
from world_model.contracts import ContractError,WorldSpec
from world_model.provenance import snapshot_source
from world_model.safe_io import file_identity,load_json,resolve_asset,write_new_json


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("project-root","bindings","world","output"):
        p.add_argument("--"+name,type=Path,required=True)
    args = p.parse_args()
    root = args.project_root.resolve(strict=True)
    bindings = load_json(args.bindings)
    if bindings["references_verified"] is not True or bindings["errors"]:
        raise ContractError("Verified corrected binding audit required")
    world = WorldSpec.from_dict(load_json(args.world))
    assets = {row["asset_id"]:row for row in bindings["assets"]}
    references,inputs = {},[]
    def reference(path,expected=None):
        actual = file_identity(path)
        if expected is not None and actual != {k:expected[k] for k in ("sha256","bytes")}:
            raise ContractError("Registration input differs from verified binding: "+str(path))
        row = {"path":path.relative_to(root).as_posix(),**actual}
        inputs.append(row)
        return row
    reference(args.bindings.resolve(strict=True))
    reference(args.world.resolve(strict=True))
    for slug,t in bindings["terrain"].items():
        if slug == "farhold_group":
            continue  # frame/world-island topology is a separate adapter
        row = assets[t["grid"]["registration_asset_id"]]
        if row["root"] != "project":
            raise ContractError("This profile adapter requires explicitly live registration metadata")
        path = resolve_asset(root,row["path"])
        source = reference(path,row)
        references[slug] = {"kind":"fitted_south_polar" if slug == "polnaria" else "continuous_chain",
            "shape":t["grid"]["shape"],"registration_asset_id":row["asset_id"],"original":source,"metadata":load_json(path)}
    diagnostic = resolve_asset(root,"ChatGPT/physical_model/outputs/s7_readiness_audit_20260920_01/native_transform.json")
    old_sources = []
    for digest in ("657f19fe54774030833d85092aae48abc6c014b76c71e291e37b77a0124e9e32",
                   "ecab189e46f2d92b77585d6bc0f0dadc86689edfd3f30b577282882cc975e404"):
        path = resolve_asset(root,f"v3_new_world/modeling/registry/code_store/{digest[:2]}/{digest}.py")
        row = reference(path)
        if row["sha256"] != digest:
            raise ContractError("Frozen geometry source identity differs")
        old_sources.append(row)
    diagrow = reference(diagnostic)
    # Numeric bounds are from frozen metric source, not a rounded constants table.
    doc = {"schema":"cearoi-registration-reference-v1","_meta":"Migration references; candidate positions and historical maps retain their original authority",
        "written_utc":datetime.now(timezone.utc).isoformat(),"world_id":world.world_id,"radius_m":world.planet.radius_m,
        "world_bounds_deg":{"north":84.375,"south":-84.375,"west":0.,"east":360.},
        "polar_supported_colat_deg":90.,"support_note":"Spherical fitted metric; support radius is an implementation bound, not a revised authored rim",
        "references":references,"saved_diagnostic":{"original":diagrow,"metadata":load_json(diagnostic)},"frozen_sources":old_sources,
        "inputs":inputs,"excluded":["Farhold/world-island frames","raster resampling","land-mask adoption","finite-cell rotated/polar area"],
        "builder":snapshot_source(Path(__file__),PACKAGE/"evidence/source_store")}
    write_new_json(args.output,doc)
    print({"references":len(references),"inputs":len(inputs),"output":str(args.output)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
