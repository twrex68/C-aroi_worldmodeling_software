"""Derive a Cëaroi historical schema review from verified headers and frozen code.

Reads bounded metadata/source only, executes no inherited code, imports no NumPy,
and does not rehash/reopen array payloads or claim complete dependency closure.
"""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


def read(path, maximum=2 * 1024**2):
    with path.open("rb") as stream:
        data = stream.read(maximum + 1)
    if len(data) > maximum:
        raise ValueError(f"Metadata/source exceeds read budget: {path}")
    return data


def ident(path, data):
    return {"path": str(path), "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def asset_path(asset, roots):
    root = roots[asset["root"]]
    relative = Path(asset["path"])
    if relative.is_absolute():
        raise ValueError("Asset path must be root-relative")
    path = (root / relative).resolve(strict=True)
    if not path.is_relative_to(root):
        raise ValueError("Asset escaped explicit root")
    return path


def expression(node):
    return ast.unparse(node)[:800]


def source_inventory(text):
    tree = ast.parse(text)
    imports, reads, constants, defaults = [], [], {}, []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            imports.append({"line": node.lineno, "expression": expression(node)})
        if isinstance(node, ast.Call):
            call = expression(node.func)
            if (call in {"open", "np.load", "json.load", "CL.load", "Path", "os.getenv"}
                    or call.endswith((".read_text", ".read_bytes", ".glob", ".rglob", ".open"))):
                reads.append({"line": node.lineno, "expression": expression(node),
                              "classification": "candidate static read/path; unresolved until consumer trace"})
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in {"YEAR_ED", "N_PHASE", "PHASE_D"}:
                    constants[target.id] = {"line": node.lineno, "expression": expression(node.value)}
                if isinstance(target, ast.Name) and target.id == "FREEZE":
                    defaults.append({"line": node.lineno, "expression": expression(node.value)})
    return {"imports": sorted(imports, key=lambda x: x["line"]),
            "candidate_reads_and_paths": sorted(reads, key=lambda x: x["line"]),
            "phase_constants": constants, "default_freeze": defaults}


NATIVE = {
    "Q_ann_m3s": ("m3 s-1", "annual_mean", "year_row_col"),
    "runoff_mm_yr": ("mm", "annual_total", "year_row_col"),
    "P_mm_yr": ("mm", "annual_total", "year_row_col"),
    "aet_mm_yr": ("mm", "annual_total", "year_row_col"),
    "pet_mm_yr": ("mm", "annual_total", "year_row_col"),
    "swe_peak_mm": ("mm", "maximum_phase_end_state", "year_row_col"),
    "rcv": ("flat cell index / sentinel", "static", "flat_cell"),
    "dest_kind": ("categorical", "static", "row_col"),
    "reservoir": ("component label", "static", "row_col"),
    "strahler": ("stream order", "annual_selected_network", "row_col"),
    "river_class": ("discharge category", "annual_selected_network", "row_col"),
    "terminal_lake": ("boolean", "modeled_lake_extent", "row_col"),
    "river_idx": ("flat cell index", "annual_selected_network", "river"),
    "river_Q_phase_m3s": ("m3 s-1", "phase_mean", "river_phase"),
    "F_filled": ("m", "routing_conditioned_height", "row_col"),
    "valley_lake": ("boolean", "modeled_tarn_extent", "row_col"),
    "breached": ("boolean", "routing_conditioning_mask", "row_col"),
}
FORCING = {
    **{name: ("mm", "phase_total", "phase_row_col") for name in
       ["runoff_phases", "aet_phases", "pet_phases", "P_mm_phases"]},
    "swe_phases": ("mm", "phase_end_state", "phase_row_col"),
    **{name: ("mm", "annual_total", "year_row_col") for name in
       ["Q_year", "AET_year", "PET_year", "P_year", "glacier_release_year"]},
    **{name: ("boolean", "static", "row_col") for name in ["open_water", "soil", "land"]},
    "lat": ("degree_north", "static", "row"),
    "Ra_phases_lat": ("W m-2", "phase_mean", "phase_row"),
    "basis": ("text", "metadata", "scalar"),
}


def fields(asset, definitions, phase_count):
    headers = {h["member"]: h for h in asset["array_headers"]}
    if len(headers) != len(asset["array_headers"]) or set(headers) != set(definitions):
        raise ValueError("Unexpected or duplicate archive members")
    anchor = headers["Q_ann_m3s" if definitions is NATIVE else "Q_year"]["shape"]
    if len(anchor) != 2 or any(type(v) is not int or v <= 0 for v in anchor):
        raise ValueError("Invalid native dimensions")
    rows, cols = anchor
    rivers = headers["river_idx"]["shape"][0] if definitions is NATIVE else None
    shapes = {"row_col": [rows, cols], "year_row_col": [rows, cols],
              "flat_cell": [rows * cols], "river": [rivers], "river_phase": [rivers, phase_count],
              "phase_row_col": [phase_count, rows, cols], "row": [rows],
              "phase_row": [phase_count, rows], "scalar": []}
    result = []
    for member, (units, meaning, axes) in definitions.items():
        header = headers[member]
        if header["shape"] != shapes[axes] or header["fortran_order"]:
            raise ValueError(f"Axis/shape/order differs for {member}")
        expected = ("|b1" if units == "boolean" else "<i8" if member in {"rcv", "river_idx"}
                    else "<i4" if member == "reservoir" else "|u1" if member in
                    {"dest_kind", "strahler", "river_class"} else "<f8" if member == "lat" else "<f4")
        if (member == "basis" and not header["dtype"].startswith("<U")) or (member != "basis" and header["dtype"] != expected):
            raise ValueError(f"Unexpected dtype for {member}")
        result.append({"member": member, "units": units, "temporal_meaning": meaning,
                       "axes": axes, "header": header,
                       "source": "frozen producer/kernel inspection; not payload acceptance"})
    return {"asset_id": asset["asset_id"], "array_identity": {k: asset[k] for k in
            ["root", "path", "sha256", "bytes"]}, "grid_shape": anchor, "fields": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["project-root", "cold-root", "bindings", "report", "source-store"]:
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    roots = {"project": args.project_root.resolve(strict=True),
             "rf1_cold": args.cold_root.resolve(strict=True)}
    binding_data = read(args.bindings)
    binding = json.loads(binding_data)
    if binding["schema"] != "cearoi-legacy-bindings-v1" or not binding["references_verified"] or binding["errors"]:
        raise ValueError("Verified successful historical binding report required")
    assets = {a["asset_id"]: a for a in binding["assets"]}
    source_ids = sorted({ref for row in binding["pass1"].values() for ref in row["recorded_code"]})
    sources, constants = [], None
    for ref in source_ids:
        asset = assets[ref]
        path = asset_path(asset, roots)
        data = read(path)
        if hashlib.sha256(data).hexdigest() != asset["sha256"] or len(data) != asset["bytes"]:
            raise ValueError(f"Frozen source identity differs: {ref}")
        inventory = source_inventory(data.decode("utf-8-sig"))
        sources.append({"asset_id": ref, "identity": ident(path, data), "inventory": inventory})
        if inventory["phase_constants"]:
            if constants is not None and constants != inventory["phase_constants"]:
                raise ValueError("Multiple inconsistent phase definitions")
            constants = inventory["phase_constants"]
    if not constants or {k: v["expression"] for k, v in constants.items()} != {
            "N_PHASE": "16", "YEAR_ED": "620.0", "PHASE_D": "YEAR_ED / N_PHASE"}:
        raise ValueError("Inspected legacy phase convention differs; review before deriving units")
    native, forcing, provenance = [], [], []
    for generation, row in binding["pass1"].items():
        asset = assets[row["provenance"]]
        path = asset_path(asset, roots)
        data = read(path)
        if hashlib.sha256(data).hexdigest() != asset["sha256"] or len(data) != asset["bytes"]:
            raise ValueError("Historical provenance identity differs")
        prov = json.loads(data)
        provenance.append({"generation": generation, "asset_id": asset["asset_id"],
                           "identity": ident(path, data), "recorded_inputs": prov["inputs"],
                           "command": prov["run"].get("command"),
                           "scope": "Empty recorded inputs do not prove absence of data reads"})
        for ref in row["outputs"]:
            output = assets[ref]
            names = {h["member"] for h in output["array_headers"]}
            if "Q_ann_m3s" in names:
                native.append({"generation": generation, **fields(output, NATIVE, 16)})
            elif "runoff_phases" in names:
                forcing.append({"generation": generation, **fields(output, FORCING, 16)})
    if len(native) != 11 or len(forcing) != 1:
        raise ValueError("Expected eleven native continental arrays and one forcing array")
    report = {"schema": "historical-hydrology-schema-review-v1",
              "written_utc": datetime.now(timezone.utc).isoformat(),
              "binding_identity": ident(args.bindings.resolve(), binding_data),
              "tool_identity": ident(Path(__file__).resolve(), read(Path(__file__))),
              "sources": sources, "provenance": provenance,
              "native": native, "forcing": forcing,
              "phase_axis": {"count": 16, "year_earth_days": 620, "phase_seconds": 3348000,
                             "year_seconds": 53568000, "origin": "perihelion",
                             "intervals": "equal orbital time fractions [k,k+1)/16"},
              "receiver_encoding": {"index": "row*columns+column, C order", "outside": -3,
                                    "sea_or_domain_outlet": -1, "terminal": -2},
              "destination_encoding": {"outside": 0, "sea": 1, "terminal": 2},
              "members_reviewed": sum(len(v["fields"]) for v in native + forcing),
              "payloads_reopened": False, "full_dependency_closure": False,
              "limits": ["Definitions derived from previously verified headers and inspected frozen code.",
                         "No payload mask/value/index/cycle/conservation validation performed.",
                         "World-island summary is not a native raster; excluded from 203 members.",
                         "Static read/import listing is a tracing aid, not complete recursive closure.",
                         "This review does not implement generic tensor validators or geometry."]}
    args.source_store.mkdir(parents=True, exist_ok=True)
    own_data = read(Path(__file__))
    snapshot = args.source_store / (hashlib.sha256(own_data).hexdigest() + ".py")
    if snapshot.exists():
        if read(snapshot) != own_data:
            raise ValueError("Existing snapshot differs")
    else:
        with snapshot.open("xb") as stream:
            stream.write(own_data)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print(json.dumps({"native_arrays": len(native), "forcing_arrays": len(forcing),
                      "members_reviewed": report["members_reviewed"], "frozen_sources": len(sources),
                      "empty_recorded_input_lists": sum(not p["recorded_inputs"] for p in provenance),
                      "full_dependency_closure": False}))


if __name__ == "__main__":
    main()
