"""Extend the existing native import checker to the complete source field.

REUSE CHECK: _scratch/native_import_restart_readback_20261025_v2.py already
implements independent tile coverage, NPZ member hashes and delayed receipts
for the bounded proof. This same-line version adds a parameterized full-source
branch; the bounded branch stays byte-for-byte identical in executable logic.
"""
import ast
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "_scratch/native_import_restart_readback_20261025_v2.py"
TARGET = SCRIPTS / "_scratch/native_import_restart_readback_20261025_v3.py"
EXPECTED = "6e57521eb8dee5f9d02d1df20802fdd52f69fbac6f51162a2e1060831ebb7f91"

FULL = '''def full_source_main():
    ap = argparse.ArgumentParser(description="Independent complete native Stage C readback")
    ap.add_argument("--full-source", action="store_true", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--profile", required=True)
    ap.add_argument("--profile-sha256", required=True)
    ap.add_argument("--owner-report-base", required=True)
    ap.add_argument("--schema-receipt", required=True)
    ap.add_argument("--schema-receipt-sha256", required=True)
    ap.add_argument("--receipt", required=True)
    ap.add_argument("--delayed", action="store_true")
    ap.add_argument("--prior-receipt")
    a = ap.parse_args()
    out, profile, receipt = map(Path, (a.out, a.profile, a.receipt))
    owner_base, schema_path = map(Path, (a.owner_report_base, a.schema_receipt))
    if (not out.is_absolute() or out.parent.resolve() != RF.resolve()
            or not out.is_dir() or out.is_symlink()
            or not profile.is_absolute() or not profile.is_file()
            or not profile.resolve().is_relative_to(ROOT)
            or not schema_path.is_absolute() or not schema_path.is_file()
            or not schema_path.resolve().is_relative_to(ROOT)
            or not owner_base.is_absolute() or owner_base.suffix
            or not owner_base.resolve().is_relative_to(ROOT)
            or not receipt.is_absolute() or receipt.exists()
            or not receipt.resolve().is_relative_to(ROOT)):
        raise ValueError("Fresh project receipt and exact source paths required")
    if digest(profile) != a.profile_sha256 or digest(schema_path) != a.schema_receipt_sha256:
        raise ValueError("Source or accepted bounded schema identity changed")
    schema = read_json(schema_path)
    expected_dtypes = schema.get("field_dtypes")
    if (schema.get("passed") is not True or schema.get("members_verified") != 50
            or not isinstance(expected_dtypes, dict) or len(expected_dtypes) != 50):
        raise ValueError("Bounded field schema is not accepted")
    if a.delayed:
        if not a.prior_receipt:
            raise ValueError("Delayed full read requires primary receipt")
        previous = Path(a.prior_receipt)
        if (not previous.is_absolute() or not previous.is_file()
                or previous.is_symlink() or not previous.resolve().is_relative_to(ROOT)
                or time.time() - previous.stat().st_mtime < 10):
            raise ValueError("Primary receipt absent or too recent")
        primary = read_json(previous)
        if primary.get("schema") != "full-native-source-readback-v1" or primary.get("passed") is not True:
            raise ValueError("Primary source receipt not passing")
    elif a.prior_receipt:
        raise ValueError("Primary read cannot name a prior receipt")
    else:
        primary = None
    cfg = read_json(profile)
    shape = tuple(cfg["native_shape_yx"])
    rollout = read_json(ROOT / cfg["rollout"]["path"])
    groups, tiles = len(rollout["groups"]), cfg["rollout"]["tiles"]
    if (len(shape) != 2 or min(shape) <= 0 or groups <= 0 or tiles <= 0
            or cfg.get("sheet") != a.slug
            or cfg["native_cells"] != shape[0] * shape[1]
            or cfg["claims"]["terrain_complete"] is not False):
        raise ValueError("Full native source extent differs from accepted profile")
    # Reuse v2's independent hashes and non-overlapping native-box coverage.
    checked_tiles = source_coverage(profile, a.profile_sha256, groups, shape,
                                    tiles, groups, tiles)
    # Sample the imported values against independently hashed native payloads
    # in both edge tiles and in every present physical Carry class.
    selected = {}
    for group in rollout["groups"]:
        control = read_json(ROOT / group["producer_control"]["path"])
        for tile in control["tiles"]:
            selected.setdefault("first", tile)
            for category in ("water", "island", "bank", "valley"):
                if tile["counts"][category] > 0:
                    selected.setdefault(category, tile)
            selected["last"] = tile
    if set(selected) != {"first", "water", "island", "bank", "valley", "last"}:
        raise ValueError("Missing physical source sample class")
    n, p = cfg["native_roles"], cfg["land_priority_roles"]
    source_names = {"z_start": "z_start", "source_reference_m": n["reference"],
                    "source_cls": n["class"], "source_lake_id": n["lake_id"],
                    "source_water_surface_m": n["water_surface"],
                    "source_water_bed_m": n["water_bed"],
                    "source_water_depth_m": n["water_depth"],
                    "source_water_feature_id": n["water_feature_id"],
                    "source_water_island": n["water_island"],
                    "source_bank_active": p["bank_active"],
                    "source_design_target_m": p["design_target"],
                    "protect": n["driver_protect"],
                    "source_valley_active": p["valley_active"],
                    "source_land_target_m": p["land_target"],
                    "source_land_shift_m": p["land_shift"]}
    samples = {name: [] for name in source_names}
    for tile in {row["tile_id"]: row for row in selected.values()}.values():
        payload = ROOT / tile["payload"]["path"]
        if digest(payload) != tile["payload"]["sha256"]:
            raise ValueError("Selected physical source payload changed")
        box = tile["bbox"]
        with np.load(payload, allow_pickle=False) as native:
            for name, original in source_names.items():
                samples[name].append((box, native[original].copy()))
    work = out.with_name("_work_" + out.name + "_verified_native")
    slab = work / "field.bin"
    field = out / f"{a.slug}_uplift_field.npz"
    table_path = out / f"{a.slug}_uplift_table.json"
    provenance_path = out / "PROVENANCE.json"
    if any(not p.is_file() or p.is_symlink() for p in (slab, field, table_path, provenance_path)):
        raise ValueError("Saved source field, slab, table or provenance missing")
    table, provenance = read_json(table_path), read_json(provenance_path)
    report = table["verified_native_import"]
    if (table.get("generation") != out.name or table.get("source_pre_fit") is not True
            or table.get("terrain_complete") is not False
            or table["inputs"]["verified_native_profile_sha256"] != a.profile_sha256
            or provenance.get("schema") != "cearoi-provenance-v1"
            or provenance.get("generation") != out.name
            or provenance["run"]["return_code"] != 0
            or not provenance["run"]["command"][0].endswith("l3_uplift_field_v34.py")
            or report.get("tiles") != tiles or report.get("cells") != shape[0] * shape[1]
            or report.get("terrain_complete") is not False
            or set(report["fields"]) != set(expected_dtypes)
            or slab.stat().st_size != report["staging_raw_bytes"]):
        raise ValueError("Stage C source provenance or registration mismatch")
    starts, results = [], []
    for index in (1, 2):
        stem = owner_base.with_name(f"{owner_base.name}_{index:04d}")
        start_path = stem.with_name(stem.name + ".start.json")
        if not start_path.exists():
            if index == 1:
                raise ValueError("Owned import report missing")
            break
        start, result = owner_pair(stem, work, out)
        starts.append(start); results.append(result)
    if (results[-1]["state"] != "WORKER_EXITED" or results[-1]["exit_code"] != 0
            or any(r["state"] != "HOST_INTERRUPTED" for r in results[:-1])
            or any(s["command"] != starts[0]["command"] or s["limits"] != starts[0]["limits"]
                   for s in starts)
            or any("l3_uplift_field_v34.py" not in " ".join(s["command"]) for s in starts)):
        raise ValueError("Owned import attempt history differs from source contract")
    actual_dtypes = {}
    counts = {}
    count_fields = {"source_selected_water": "wet_cells",
                    "source_water_island": "island_cells",
                    "source_bank_active": "bank_cells",
                    "source_valley_active": "valley_cells"}
    raw_bytes = 0
    with np.load(field, allow_pickle=False) as archive:
        if set(archive.files) != set(expected_dtypes):
            raise ValueError("Complete native field inventory differs")
        for name in sorted(expected_dtypes):
            array = archive[name]
            if (array.shape != shape or array.dtype.str != expected_dtypes[name]
                    or hashlib.sha256(memoryview(np.ascontiguousarray(array)).cast("B")).hexdigest()
                    != report["fields"][name]):
                raise ValueError("Complete source member differs: " + name)
            raw_bytes += array.nbytes
            actual_dtypes[name] = array.dtype.str
            for box, original in samples.get(name, ()):
                y0, y1, x0, x1 = box
                if not np.array_equal(array[y0:y1, x0:x1], original):
                    raise ValueError("Native source tile differs in imported field: " + name)
            if name in count_fields:
                counts[count_fields[name]] = int(np.count_nonzero(array))
    if (raw_bytes != slab.stat().st_size
            or any(counts.get(k) != report.get(k) for k in count_fields.values())
            or digest(field) != report["npz_sha256"]
            or field.stat().st_size != report["npz_bytes"]):
        raise ValueError("Complete source byte or wet/island/bank/valley count mismatch")
    receipt_data = dict(schema="full-native-source-readback-v1", passed=True,
                        delayed=a.delayed, checked_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                        generation=out.name, source_tiles=checked_tiles, cells=shape[0] * shape[1],
                        members_verified=len(actual_dtypes), field_dtypes=actual_dtypes,
                        feature_counts=counts, npz_sha256=digest(field),
                        source_pre_fit=True, terrain_complete=False)
    if primary and (primary.get("generation") != out.name
                    or primary.get("npz_sha256") != receipt_data["npz_sha256"]
                    or primary.get("field_dtypes") != actual_dtypes):
        raise ValueError("Delayed source read differs from primary")
    temporary = receipt.with_name(receipt.name + ".tmp")
    with temporary.open("x", encoding="utf-8") as stream:
        json.dump(receipt_data, stream, indent=2)
        stream.flush(); os.fsync(stream.fileno())
    os.replace(temporary, receipt)
    print(json.dumps(dict(passed=True, delayed=a.delayed, source_tiles=checked_tiles,
                          members_verified=len(actual_dtypes))), flush=True)


'''


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected v2 checker edit site")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: native checker v2 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, '"""Independent saved-file check for the tracked bounded v9 import.',
                '"""Native source readback v3: bounded proof plus full-source check.\n'
                'REUSE CHECK: v2 owns independent tile, NPZ and delayed checks.\n'
                'The opt-in full-source branch reuses them on the accepted profile.\n\n'
                'Independent saved-file check for the tracked bounded v9 import.')
    body = once(body, '\nif __name__ == "__main__":\n    main()',
                '\n' + FULL + 'if __name__ == "__main__":\n'
                '    if "--full-source" in __import__("sys").argv[1:]:\n'
                '        full_source_main()\n'
                '    else:\n'
                '        main()')
    ast.parse(body, filename=str(TARGET))
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: checker v3 exists with different content")
    else:
        tmp = TARGET.with_name(TARGET.name + ".tmp")
        with tmp.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body); stream.flush()
        tmp.replace(TARGET)
    print(sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
