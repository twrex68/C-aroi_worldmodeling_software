"""Coverage/binding pass over the LP production manifest (integration plan step 1).

REUSE CHECK: production_readiness.py owns manifest validation and identity
checks; safe_io.file_identity owns hashing; the owner harness owns limits.
This module only joins the validated manifest, the legacy district inventory
and the staged authored composition into one coverage matrix. It runs no
terrain, qualifies no bank, extends no approved bank scope and never writes a
readiness or acceptance claim. Blocked rows are the product, not a failure.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .contracts import ContractError
from .production_readiness import validate_manifest
from .safe_io import file_identity

SCHEMA = "lp-subclass-coverage-v1"

# Binding states this pass may assign. Nothing here implies readiness.
BOUND_PARTIAL = "bound_partial_subclass_verification_pending"
BLOCKED_SCOPE = "blocked_subclass_determination_and_author_bank_scope"
BLOCKED_ABSENT = "blocked_no_qualified_bank_for_class"


def classify_row(row: dict, bank_scope: dict, banked_classes: set) -> dict:
    """Assign one explicit binding state; unknown fallback is refused."""
    citing = sorted(bank_id for bank_id, ids in bank_scope.items() if row["id"] in ids)
    if row["bank_ids"]:
        if sorted(row["bank_ids"]) != citing:
            raise ContractError("District cites a bank outside its declared scope: " + row["id"])
        return {"binding": BOUND_PARTIAL, "banks": citing,
                "action": "Run and verify subclass binding evidence on the production field"}
    if row["class_id"] in banked_classes:
        return {"binding": BLOCKED_SCOPE, "banks": [],
                "action": ("Subclass determination required; any reuse of an existing bank "
                           "is an author scope decision, never an automatic extension")}
    return {"binding": BLOCKED_ABSENT, "banks": [],
            "action": "Acquire and qualify a 6-12 example bank for the determined subclass"}


def bbox_blocks_to_px(bbox_blocks, block_px: int, shape) -> tuple:
    """[y0,x0,y1,x1] in inclusive blocks -> half-open native pixel bounds."""
    y0, x0, y1, x1 = bbox_blocks
    if not (0 <= y0 <= y1 and 0 <= x0 <= x1):
        raise ContractError("District bbox is not a valid block rectangle")
    return (y0 * block_px, x0 * block_px,
            min((y1 + 1) * block_px, shape[0]), min((x1 + 1) * block_px, shape[1]))


def feature_points(node, out: list) -> list:
    """Collect every {y:, x:} coordinate pair in a feature record."""
    if isinstance(node, dict):
        y, x = node.get("y"), node.get("x")
        if isinstance(y, (int, float)) and isinstance(x, (int, float)) and not isinstance(y, bool) and not isinstance(x, bool):
            out.append((float(y), float(x)))
        for value in node.values():
            feature_points(value, out)
    elif isinstance(node, list):
        for value in node:
            feature_points(value, out)
    return out


def feature_bbox(feature: dict):
    points = feature_points(feature, [])
    if not points:
        return None
    ys = [p[0] for p in points]
    xs = [p[1] for p in points]
    return (min(ys), min(xs), max(ys), max(xs))


def boxes_intersect(a, b) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def build_matrix(manifest: dict, inventory: dict, composition: dict | None,
                 raise_counts: dict | None) -> dict:
    validate_manifest(manifest)
    instances = {row["district_instance_id"]: row for row in inventory["instances"]}
    manifest_rows = {row["id"]: row for row in manifest["districts"]}
    if set(instances) != set(manifest_rows):
        raise ContractError("Manifest districts disagree with the bound inventory")
    bank_scope = {bank["id"]: set(bank["district_ids"]) for bank in manifest["reference_banks"]}
    banked_classes = {manifest_rows[district]["class_id"]
                      for ids in bank_scope.values() for district in ids}

    block_px = inventory["block_px"]
    shape = tuple(inventory["coverage"]["native_shape"])
    window = None
    district_boxes = {}
    rows = []
    for district_id in sorted(manifest_rows):
        manifest_row = manifest_rows[district_id]
        instance = instances[district_id]
        geometry = instance["geometry"]
        box = bbox_blocks_to_px(geometry["bbox_blocks"], block_px, shape)
        district_boxes[district_id] = box
        verdict = classify_row(manifest_row, bank_scope, banked_classes)
        rows.append({
            "id": district_id,
            "class_id": manifest_row["class_id"],
            "class_name": manifest["legacy_classes"][manifest_row["class_id"]],
            "manifest_subclass_status": manifest_row["subclass_status"],
            "area_km2": geometry["area_km2"],
            "bbox_blocks": geometry["bbox_blocks"],
            "mean_lat": geometry.get("mean_lat"),
            "glacial": bool(instance.get("glacial")),
            "boundary_contract_ids": len((instance.get("boundary_contract") or {}).get("contract_ids") or []),
            "author_note": instance.get("note"),
            "authored_composition": {"features_total": 0, "authored_strokes": 0,
                                     "authored_kinds": {}},
            "r138_raise_px": (raise_counts or {}).get(district_id, 0),
            **verdict,
        })
    by_id = {row["id"]: row for row in rows}

    unassigned_features = 0
    if composition is not None:
        window = composition.get("window")
        for feature in composition["features"]:
            box = feature_bbox(feature)
            if box is None:
                unassigned_features += 1
                continue
            authored = feature.get("tier") == "authored_stroke"
            hit = False
            for district_id, dbox in district_boxes.items():
                if boxes_intersect(box, dbox):
                    hit = True
                    cell = by_id[district_id]["authored_composition"]
                    cell["features_total"] += 1
                    if authored:
                        cell["authored_strokes"] += 1
                        kind = str(feature.get("kind"))
                        cell["authored_kinds"][kind] = cell["authored_kinds"].get(kind, 0) + 1
            if not hit:
                unassigned_features += 1

    classes = {}
    for row in rows:
        entry = classes.setdefault(row["class_id"], {
            "class_name": row["class_name"], "instances": 0, "area_km2": 0.0,
            "binding_states": {}, "authored_strokes": 0})
        entry["instances"] += 1
        entry["area_km2"] = round(entry["area_km2"] + row["area_km2"], 1)
        entry["binding_states"][row["binding"]] = entry["binding_states"].get(row["binding"], 0) + 1
        entry["authored_strokes"] += row["authored_composition"]["authored_strokes"]

    blocked = [row["id"] for row in rows if row["binding"] != BOUND_PARTIAL]
    return {
        "schema": SCHEMA,
        "sheet": manifest["sheet"],
        "production_ready": False,
        "production_authorized": False,
        "composition_window": window,
        "district_count": len(rows),
        "bound_partial": [row["id"] for row in rows if row["binding"] == BOUND_PARTIAL],
        "blocked_count": len(blocked),
        "classes": {key: classes[key] for key in sorted(classes)},
        "unassigned_composition_features": unassigned_features,
        "rows": rows,
        "limitation": ("Coverage mapping only: it proves which footprints are bound or "
                       "blocked. It qualifies no bank, verifies no subclass and "
                       "authorizes no terrain launch."),
    }


def raise_mask_counts(mask_path: Path, inventory: dict, window_origin=(0, 0)) -> dict:
    import numpy as np

    mask = np.load(mask_path, allow_pickle=False)
    if mask.dtype != bool:
        mask = mask != 0
    block_px = inventory["block_px"]
    shape = tuple(inventory["coverage"]["native_shape"])
    oy, ox = window_origin
    counts = {}
    for row in inventory["instances"]:
        y0, x0, y1, x1 = bbox_blocks_to_px(row["geometry"]["bbox_blocks"], block_px, shape)
        sy0, sx0 = max(y0 - oy, 0), max(x0 - ox, 0)
        sy1, sx1 = min(y1 - oy, mask.shape[0]), min(x1 - ox, mask.shape[1])
        if sy0 < sy1 and sx0 < sx1:
            value = int(mask[sy0:sy1, sx0:sx1].sum())
            if value:
                counts[row["district_instance_id"]] = value
    return {"shape": list(mask.shape), "window_origin": list(window_origin), "counts": counts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--composition", type=Path)
    parser.add_argument("--raise-mask", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    inventory_record = manifest["district_inventory"]
    inventory_path = args.root / inventory_record["path"]
    if file_identity(inventory_path)["sha256"] != inventory_record["sha256"]:
        raise ContractError("District inventory disagrees with the manifest identity")
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))

    inputs = {"manifest": {"path": str(args.manifest), **file_identity(args.manifest)},
              "district_inventory": {"path": inventory_record["path"],
                                     "sha256": inventory_record["sha256"]}}
    composition = None
    if args.composition is not None:
        inputs["composition"] = {"path": str(args.composition), **file_identity(args.composition)}
        composition = json.loads(args.composition.read_text(encoding="utf-8"))

    raise_counts = None
    raise_report = None
    if args.raise_mask is not None:
        inputs["raise_mask"] = {"path": str(args.raise_mask), **file_identity(args.raise_mask)}
        window = (composition or {}).get("window") or {}
        import numpy as np

        probe = np.load(args.raise_mask, allow_pickle=False, mmap_mode="r")
        native = tuple(inventory["coverage"]["native_shape"])
        if tuple(probe.shape) == native:
            origin = (0, 0)
        elif window and tuple(probe.shape) == (window["h"], window["w"]):
            origin = (window["y0"], window["x0"])
        else:
            raise ContractError("Raise mask shape matches neither the native grid nor the composition window")
        del probe
        raise_report = raise_mask_counts(args.raise_mask, inventory, origin)
        raise_counts = raise_report["counts"]

    matrix = build_matrix(manifest, inventory, composition, raise_counts)
    matrix["inputs"] = inputs
    if raise_report is not None:
        matrix["r138_raise_mask"] = {key: raise_report[key] for key in ("shape", "window_origin")}
    args.out.mkdir(parents=True, exist_ok=True)
    out_path = args.out / "COVERAGE_MATRIX.json"
    with out_path.open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(matrix, indent=1))
    print(json.dumps({"rows": matrix["district_count"], "blocked": matrix["blocked_count"],
                      "bound_partial": matrix["bound_partial"],
                      "unassigned_composition_features": matrix["unassigned_composition_features"],
                      "out": str(out_path)}, indent=2))


if __name__ == "__main__":
    main()
