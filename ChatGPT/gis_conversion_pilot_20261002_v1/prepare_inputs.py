"""Freeze explicit pilot inputs and verify source hashes without GIS dependencies."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json(path, data):
    with Path(path).open("x", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False, allow_nan=False)
        handle.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--master", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    master = args.master.resolve()
    if PROJECT not in master.parents:
        raise ValueError("Pilot master must be in the shared project")
    start = time.monotonic()
    records = out / "records"
    records.mkdir()
    files = []
    seen = {}

    def capture(path, role, expected=None, snapshot=None):
        path = Path(path).resolve()
        if path in seen:
            item = seen[path]
            if expected and item["sha256"] != expected:
                raise ValueError(f"Conflicting hash for {path}")
            return item
        before = path.stat()
        actual = sha256(path)
        after = path.stat()
        if before.st_size != after.st_size or before.st_mtime_ns != after.st_mtime_ns:
            raise RuntimeError(f"Input changed while hashing: {path}")
        if expected and actual != expected:
            raise ValueError(f"Source manifest hash mismatch: {path}")
        item = {"path": str(path), "role": role, "sha256": actual,
                "bytes": after.st_size, "mtime_ns": after.st_mtime_ns,
                "expected_sha256": expected, "matches_expected": actual == expected if expected else None}
        if snapshot:
            target = records / snapshot
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
            if sha256(target) != actual:
                raise RuntimeError("Metadata snapshot changed during capture")
            item["snapshot"] = str(target.relative_to(out)).replace("\\", "/")
        files.append(item)
        seen[path] = item
        return item

    for name in ["grid_and_datum.json", "stitch_input_manifest.json", "source_ownership.json",
                 "field_schema.json", "resampling_contract.json", "index.json", "report.json"]:
        capture(master / name, "master_metadata", snapshot=name)
    manifest = read_json(master / "stitch_input_manifest.json")
    grid = read_json(master / "grid_and_datum.json")
    if manifest["schema"] != "cearoi_stitch_input_manifest_v1" or grid["schema"] != "cearoi_grid_and_datum_v1":
        raise ValueError("Unknown input schema; reconcile before exporting")
    sources = manifest["sources"]
    if len(sources) != 12 or len({s["slug"] for s in sources}) != 12:
        raise ValueError("Expected twelve unique frozen pilot source frames")
    headers = []
    for source in sources:
        slug = source["slug"]
        for role in ["heights", "partition", "transform"]:
            item = source[role]
            capture(item["path"], f"{slug}:{role}", expected=item["sha256"],
                    snapshot=f"transforms/{slug}.json" if role == "transform" else None)
        array = np.load(source["heights"]["path"], mmap_mode="r", allow_pickle=False)
        if list(array.shape) != source["heights"]["shape"] or str(array.dtype) != "float32":
            raise ValueError(f"Unexpected elevation header: {slug}")
        headers.append({"slug": slug, "shape": list(array.shape), "dtype": str(array.dtype)})
        del array
        print(f"Frozen {slug}", flush=True)

    registry_root = PROJECT / "v3_new_world/modeling/registry"
    registries = list(registry_root.glob("GENERATION_REGISTRY_*.json"))
    def order(path):
        match = re.fullmatch(r"GENERATION_REGISTRY_(\d{8})_v(\d+)\.json", path.name)
        return (int(match[1]), int(match[2])) if match else (0, 0)
    latest = max(registries, key=order)
    capture(latest, "registry_inventory_only", snapshot="registry.json")
    integrity = PROJECT / "v3_new_world/modeling/intermediates/rf1" / f"stitch_rechecks_{manifest['tag']}_v2/integrity_report.json"
    if integrity.exists():
        capture(integrity, "source_acceptance_report", snapshot="source_integrity_report.json")
        gates = read_json(integrity)["gates"]
    else:
        gates = {"source_acceptance": None}
    for rel in ["AUTHOR_RULINGS_2026-10-02_R119.md", "AUTHOR_RULINGS_2026-10-02_R120.md",
                "AUTHOR_RULINGS_2026-10-01_R114.md", "CEAROI_GIS_EXPORT_HANDOFF_2026-10-02.md",
                "CEAROI_CURRENT_STATE_MANIFEST.md", "CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md"]:
        capture(PROJECT / rel, "authority", snapshot="authority/" + Path(rel).name)
    for name in ["cearoi_native_geom_v1.py", "cearoi_metric_v1.py", "cearoi_s12_sheet_geom_v1.py",
                 "cearoi_s12_sheet_geom_v2.py", "cearoi_s12_sheet_geom_v3.py"]:
        capture(PROJECT / "v3_new_world/modeling/scripts" / name, "reference_geometry", snapshot="reference/" + name)
    capture(HERE / "PILOT_CONTRACT.json", "frozen_pilot_contract", snapshot="PILOT_CONTRACT.json")
    write_json(out / "SOURCE_LOCK.json", {
        "schema": "cearoi_gis_pilot_source_lock_v1", "created_utc": datetime.now(timezone.utc).isoformat(),
        "status": "pilot_only_not_production", "project": str(PROJECT), "master": str(master),
        "source_tag": manifest["tag"], "source_gates": gates,
        "registry": str(latest), "current_freezes": read_json(latest).get("current_freezes", []),
        "selection_reason": "Explicit provisional b1 conversion baseline; source defects remain defects; not an assertion of latest accepted terrain",
        "finished_bathymetry": False, "source_headers": headers, "files": files,
        "elapsed_seconds": round(time.monotonic() - start, 3),
        "producer": {"path": str(Path(__file__).resolve()), "sha256": sha256(__file__)},
        "python": sys.version, "numpy": np.__version__})
    print(f"SOURCE_LOCK_READY {len(files)} files; {time.monotonic()-start:.1f}s", flush=True)


if __name__ == "__main__":
    main()
