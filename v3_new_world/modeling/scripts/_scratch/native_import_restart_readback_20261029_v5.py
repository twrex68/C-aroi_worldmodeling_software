"""Native source readback v4: exact-byte physical source samples.
REUSE CHECK: v3 owns complete-field and delayed verification; the
only changed executable check handles identical NaN payloads.

Native source readback v3: bounded proof plus full-source check.
REUSE CHECK: v2 owns independent tile, NPZ and delayed checks.
The opt-in full-source branch reuses them on the accepted profile.

Independent saved-file check for the tracked bounded v9 import.

REUSE CHECK: October 19 native_import_restart_readback_20261019.py
already hashes both slabs and all 50 field members. This version accepts
fresh paths and reads the installed tracker/owner records. It does not import
the producer, declare full-sheet coverage, or accept terrain.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import time
import zipfile

import numpy as np


ROOT = Path(__file__).resolve().parents[4]
RF = ROOT / "v3_new_world/modeling/intermediates/rf1"
LEDGER = ROOT / "v3_new_world/modeling/registry/RUN_LEDGER.jsonl"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def array_header(archive, name):
    with archive.open(name + ".npy") as stream:
        major, minor = np.lib.format.read_magic(stream)
        if (major, minor) == (1, 0):
            shape, order, dtype = np.lib.format.read_array_header_1_0(stream)
        elif (major, minor) == (2, 0):
            shape, order, dtype = np.lib.format.read_array_header_2_0(stream)
        else:
            raise ValueError("Unsupported saved reference array header")
    if order or dtype.hasobject:
        raise ValueError("Unexpected source array order or object dtype")
    return tuple(shape), dtype.str


def source_coverage(profile_path, profile_sha256, group_count, shape, expected_tiles,
                    expected_source_groups, expected_source_tiles):
    """Independently hash selected source tiles and check their native boxes."""
    if digest(profile_path) != profile_sha256:
        raise ValueError("Verified source profile changed")
    profile = read_json(profile_path)

    def checked(ref):
        candidate = ROOT / ref["path"]
        path = candidate.resolve()
        if (not path.is_relative_to(ROOT) or candidate.is_symlink()
                or not path.is_file()):
            raise ValueError("Missing or linked verified source input")
        if digest(path) != ref["sha256"]:
            raise ValueError("Verified source input hash differs")
        return path

    rollout = read_json(checked(profile["rollout"]))
    if (rollout.get("passed") is not True
            or group_count <= 0 or group_count > len(rollout["groups"])
            or len(rollout["groups"]) != expected_source_groups
            or profile["rollout"]["tiles"] != expected_source_tiles):
        raise ValueError("Verified source group inventory differs")
    covered = np.zeros(shape, dtype=np.bool_)
    identities = set()
    for number, group in enumerate(rollout["groups"][:group_count], 1):
        control = read_json(checked(group["producer_control"]))
        verified = read_json(checked(group["verifier_control"]))
        if control.get("passed") is not True or control.get("group_number") != number:
            raise ValueError("Verified native group control differs")
        if (verified.get("passed") is not True
                or verified.get("group_number") != number
                or verified.get("tiles") != len(control["tiles"])
                or verified.get("all_payload_hashes_and_shapes_verified") is not True):
            raise ValueError("Independent native group verification differs")
        for tile in control["tiles"]:
            identity = tile["tile_id"]
            if identity in identities:
                raise ValueError("Native tile identity repeated")
            identities.add(identity)
            y0, y1, x0, x1 = tile["bbox"]
            if not (0 <= y0 < y1 <= shape[0] and 0 <= x0 < x1 <= shape[1]
                    and (y1 - y0) * (x1 - x0) == tile["cells"]):
                raise ValueError("Native tile bbox outside bounded crop")
            window = covered[y0:y1, x0:x1]
            if window.any():
                raise ValueError("Native tile coverage overlaps")
            checked(tile["payload"])
            window[:] = True
    if len(identities) != expected_tiles or not covered.all():
        raise ValueError("Native tile coverage incomplete")
    return len(identities)


def owner_pair(stem, work, out):
    start = read_json(stem.with_name(stem.name + ".start.json"))
    result = read_json(stem.with_name(stem.name + ".result.json"))
    if (start.get("schema") != "owned-process-start-v1"
            or result.get("schema") != "owned-process-result-v1"
            or start.get("work") != str(work) or start.get("out") != str(out)
            or result.get("scientific_completion") is not False
            or result.get("accounting", {}).get("active_processes") != 0):
        raise ValueError("Owned process state or path mismatch")
    return start, result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True)
    ap.add_argument("--attempt1", required=True, help="absolute owner report stem")
    ap.add_argument("--attempt2", required=True, help="absolute owner report stem")
    ap.add_argument("--run-id-1", required=True)
    ap.add_argument("--run-id-2", required=True)
    ap.add_argument("--profile", required=True)
    ap.add_argument("--profile-sha256", required=True)
    ap.add_argument("--prior-proof", required=True, help="directory containing prior direct proof")
    ap.add_argument("--prior-proof-sha256", required=True, help="PROBE_RESULT.json identity")
    ap.add_argument("--producer-name", required=True)
    ap.add_argument("--receipt", required=True)
    ap.add_argument("--delayed", action="store_true")
    ap.add_argument("--prior-receipt", help="passed primary receipt; required for delayed read")
    a = ap.parse_args()
    out = Path(a.out)
    receipt = Path(a.receipt)
    stems = [Path(a.attempt1), Path(a.attempt2)]
    profile = Path(a.profile)
    prior_dir = Path(a.prior_proof)
    if (not out.is_absolute() or out.is_symlink() or out.parent.resolve() != RF.resolve()
            or not receipt.is_absolute() or receipt.exists() or receipt.is_symlink()
            or not receipt.resolve().is_relative_to(ROOT)
            or len(set(stems)) != 2 or a.run_id_1 == a.run_id_2
            or any(not p.is_absolute() or p.is_symlink()
                   or not p.resolve().is_relative_to(ROOT) for p in (profile, prior_dir))
            or not profile.is_file() or not prior_dir.is_dir()
            or len(a.profile_sha256) != 64 or len(a.prior_proof_sha256) != 64
            or not a.producer_name.endswith(".py") or "/" in a.producer_name
            or "\\" in a.producer_name
            or any(not p.is_absolute() or p.is_symlink()
                   or not p.resolve().is_relative_to(ROOT) for p in stems)):
        raise ValueError("Absolute fresh project paths required")
    prior_report_path = prior_dir / "PROBE_RESULT.json"
    if digest(profile) != a.profile_sha256 or digest(prior_report_path) != a.prior_proof_sha256:
        raise ValueError("Pinned profile or prior proof changed")
    prior_report = read_json(prior_report_path)
    prior = prior_report["result"]
    shape = tuple(prior_report["native_shape_yx"])
    expected_tiles = prior_report["source_tiles"]
    expected_slab_bytes = prior["staging_raw_bytes"]
    interrupt_after = prior_report["injected_after_tiles"]
    if (len(shape) != 2 or min(shape) <= 0 or expected_tiles <= 0
            or expected_slab_bytes <= 0 or not 0 < interrupt_after < expected_tiles):
        raise ValueError("Invalid pinned prior proof bounds")
    if a.delayed:
        if not a.prior_receipt:
            raise ValueError("Delayed read requires a prior passed receipt")
        prior_receipt = Path(a.prior_receipt)
        if (not prior_receipt.is_absolute() or not prior_receipt.is_file()
                or prior_receipt.is_symlink()
                or not prior_receipt.resolve().is_relative_to(ROOT)
                or time.time() - prior_receipt.stat().st_mtime < 10
                or read_json(prior_receipt).get("schema") != "bounded-native-tracked-readback-v2"
                or read_json(prior_receipt).get("passed") is not True
                or read_json(prior_receipt).get("run_ids") != [a.run_id_1, a.run_id_2]):
            raise ValueError("Primary readback missing or too recent")
    elif a.prior_receipt:
        raise ValueError("Primary read cannot name a prior receipt")
    work = out.with_name("_work_" + out.name + "_verified_native")
    archive = out.with_name("_recovery_" + out.name + "_verified_native_0001")
    if not out.is_dir() or not work.is_dir() or not archive.is_dir():
        raise ValueError("Bounded output, work or retained archive missing")
    if any(p.is_symlink() for p in (out, work, archive)):
        raise ValueError("Linked generation or recovery path")
    pairs = [owner_pair(p, work, out) for p in stems]
    starts, results = [p[0] for p in pairs], [p[1] for p in pairs]
    if (starts[0]["command"] != starts[1]["command"]
            or starts[0]["limits"] != starts[1]["limits"]
            or results[0]["state"] != "WORKER_FAILURE"
            or results[0]["exit_code"] == 0
            or results[1]["state"] != "WORKER_EXITED"
            or results[1]["exit_code"] != 0
            or a.producer_name not in " ".join(starts[0]["command"])):
        raise ValueError("Two owner attempts do not match the bounded contract")
    scientific = starts[0]["command"]
    if ("--profile" not in scientific or "--profile-sha256" not in scientific
            or scientific[scientific.index("--profile") + 1] != str(profile)
            or scientific[scientific.index("--profile-sha256") + 1] != a.profile_sha256):
        raise ValueError("Tracked scientific command has different source identity")
    rows = {}
    with LEDGER.open("r", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if row.get("run_id") in (a.run_id_1, a.run_id_2):
                if row["run_id"] in rows:
                    raise ValueError("Duplicate tracked run identity")
                rows[row["run_id"]] = row
    if set(rows) != {a.run_id_1, a.run_id_2}:
        raise ValueError("Missing tracked attempt ledger rows")
    first, second = rows[a.run_id_1], rows[a.run_id_2]
    rel_work = str(work.relative_to(ROOT)).replace("\\", "/")
    rel_prov = str((out / "PROVENANCE.json").relative_to(ROOT)).replace("\\", "/")
    if (first.get("return_code") == 0 or second.get("return_code") != 0
            or first.get("retained_scratch") != rel_work
            or second.get("retained_scratch") != rel_work
            or first.get("provenance") or rel_prov not in second.get("provenance", [])
            or first.get("modified_existing") or second.get("modified_existing")
            or first.get("command") != second.get("command")):
        raise ValueError("Tracked-run provenance or command mismatch")
    log_root = ROOT / "v3_new_world/modeling/registry/run_logs"
    first_log = log_root / (a.run_id_1 + "_attempt1.log")
    second_log = log_root / (a.run_id_2 + "_attempt1.log")
    marker = f"EXPECTED INTERRUPTION after {interrupt_after} verified tile reads".encode("ascii")
    if (marker not in first_log.read_bytes()
            or b"EXPECTED INTERRUPTION" in second_log.read_bytes()):
        raise ValueError("Intentional first failure or successful rebuild log mismatch")
    manifest = read_json(archive / "RETAINED_ATTEMPT.json")
    retained = archive / "work/field.bin"
    active = work / "field.bin"
    field = out / "field.npz"
    if any(p.is_symlink() or not p.is_file() for p in
           (archive / "RETAINED_ATTEMPT.json", retained, active, field,
            out / "table.json", out / "PROVENANCE.json")):
        raise ValueError("Missing or linked saved artifact")
    table = read_json(out / "table.json")
    report = table["verified_native_import"]
    if (manifest.get("schema") != "verified-native-retained-attempt-v1"
            or manifest.get("work") != str(work) or manifest.get("output") != str(out)
            or manifest.get("selected_profile_sha256") != a.profile_sha256
            or manifest.get("selected_producer") != a.producer_name
            or manifest.get("retained_work") is not True
            or manifest.get("retained_output") is not False
            or manifest.get("verified_final_table") is not False
            or (archive / "output").exists()
            or (work / "PROVENANCE.json").exists()
            or (archive / "work/PROVENANCE.json").exists()
            or not (out / "PROVENANCE.json").is_file()
            or table.get("producer") != a.producer_name or table.get("generation") != out.name
            or table.get("source_pre_fit") is not True
            or table.get("terrain_complete") is not False
            or table.get("inputs", {}).get("verified_native_profile_sha256") != a.profile_sha256
            or report.get("tiles") != expected_tiles or report.get("cells") != shape[0] * shape[1]
            or report.get("terrain_complete") is not False
            or retained.stat().st_size != expected_slab_bytes
            or active.stat().st_size != expected_slab_bytes
            or field.stat().st_size != report.get("npz_bytes")
            or digest(field) != report.get("npz_sha256")):
        raise ValueError("Saved native restart identity or artifact mismatch")
    expected = prior["fields"]
    if len(expected) != 50 or set(expected) != set(report["fields"]):
        raise ValueError("Direct proof field inventory differs")
    dtypes = {}
    diagnostic = table["diagnostic"]
    profile_data = read_json(profile)
    source_support = ROOT / profile_data["assembler"]["path"]
    if (diagnostic.get("probe_tiles") != expected_tiles
            or diagnostic.get("native_shape_yx") != list(shape)
            or diagnostic.get("injected_after_tiles") != interrupt_after
            or diagnostic.get("profile_sha256") != a.profile_sha256
            or diagnostic.get("expected_slab_bytes") != expected_slab_bytes
            or diagnostic.get("source_sha256") != prior_report["source_sha256"]
            or digest(source_support) != profile_data["assembler"]["sha256"]
            or diagnostic["source_sha256"] != profile_data["assembler"]["sha256"]
            or diagnostic.get("source_tiles") != profile_data["rollout"]["tiles"]):
        raise ValueError("Diagnostic bounds differ from pinned direct proof")
    source_tiles = source_coverage(profile, a.profile_sha256,
                                   diagnostic["probe_groups"], shape, expected_tiles,
                                   diagnostic["source_groups"], diagnostic["source_tiles"])
    prior_npz = prior_dir / "generation/field.npz"
    if digest(prior_npz) != prior["npz_sha256"]:
        raise ValueError("Direct proof NPZ identity changed")
    with zipfile.ZipFile(prior_npz) as reference_zip:
        with np.load(field, allow_pickle=False) as data:
            if set(data.files) != set(expected):
                raise ValueError("Tracked field inventory differs")
            for name in sorted(expected):
                expected_shape, expected_dtype = array_header(reference_zip, name)
                array = data[name]
                if (array.shape != shape or array.shape != expected_shape
                        or array.dtype.str != expected_dtype
                        or hashlib.sha256(memoryview(np.ascontiguousarray(array)).cast("B")).hexdigest()
                        != expected[name] or report["fields"][name] != expected[name]):
                    raise ValueError("Tracked source field differs: " + name)
                dtypes[name] = expected_dtype
    receipt_data = dict(schema="bounded-native-tracked-readback-v2", passed=True,
                        delayed=a.delayed, checked_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                        run_ids=[a.run_id_1, a.run_id_2], source_tiles=source_tiles,
                        members_verified=len(dtypes), field_dtypes=dtypes,
                        npz_sha256=digest(field), retained_slab_sha256=digest(retained),
                        active_slab_sha256=digest(active), terrain_complete=False,
                        full_source_accepted=False)
    if a.delayed and read_json(prior_receipt).get("npz_sha256") != receipt_data["npz_sha256"]:
        raise ValueError("Delayed read differs from primary receipt")
    temporary = receipt.with_name(receipt.name + ".tmp")
    with temporary.open("x", encoding="utf-8") as stream:
        json.dump(receipt_data, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, receipt)
    print(json.dumps(dict(passed=True, delayed=a.delayed, members_verified=len(dtypes))), flush=True)


def full_source_main():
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
                saved = array[y0:y1, x0:x1]
                if (saved.shape != original.shape or saved.dtype != original.dtype
                        or saved.tobytes(order="C") != original.tobytes(order="C")):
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





def bed_derivative_main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--bed-derivative',action='store_true')
    for key in ('profile','config','out','owner','receipt'):
        ap.add_argument('--'+key,required=True)
    a=ap.parse_args(); started=time.perf_counter()
    receipt=Path(a.receipt)
    if receipt.exists(): raise ValueError('Fresh derivative readback receipt required')
    import sys,traceback
    def failed(kind,value,tb):
        with receipt.with_suffix('.failure.json').open('x',encoding='utf-8') as f:
            json.dump(dict(passed=False,error=''.join(traceback.format_exception(kind,value,tb))),f,indent=2)
            f.flush();os.fsync(f.fileno())
    sys.excepthook=failed
    config=read_json(Path(a.config)); cfg=read_json(Path(a.profile)); shape=tuple(cfg['native_shape_yx'])
    if digest(Path(a.profile))!=config['source_profile_sha256']: raise ValueError('Source profile changed')
    rollout=read_json(ROOT/cfg['rollout']['path']); groups=len(rollout['groups'])
    source_coverage(Path(a.profile),config['source_profile_sha256'],groups,shape,
                    cfg['rollout']['tiles'],groups,cfg['rollout']['tiles'])
    old=ROOT/config['source_field']['path']; out=Path(a.out); slug=cfg['sheet']
    field=out/(slug+'_uplift_field.npz'); table=read_json(out/(slug+'_uplift_table.json'))
    report=table['verified_native_import']; provenance=read_json(out/'PROVENANCE.json')
    owner=read_json(Path(a.owner+'.result.json')); start=read_json(Path(a.owner+'.start.json'))
    assert owner['state']=='WORKER_EXITED' and owner['exit_code']==0
    assert owner['accounting']['active_processes']==0
    assert owner['accounting']['reported_peak_job_memory_bytes']<=start['limits']['memory_bytes']==8589934592
    assert table['producer']=='l3_uplift_field_v35.py' and table['terrain_complete'] is False
    assert provenance['run']['return_code']==0 and provenance['run']['command'][0].endswith(table['producer'])
    assert digest(old)==config['source_field']['sha256']
    assert digest(field)==report['npz_sha256']
    assert report['effective_source_derivative']['config_sha256']==digest(Path(a.config))
    assert report['bed_completion']['config']['config_sha256']==digest(Path(a.config))
    for ref in (config['assembler'],config['trace'],config['trace_driver']):
        assert digest(ROOT/ref['path'])==ref['sha256']
    verified={}; changed_fields={}; maximum_increment_error=0.
    with np.load(old,allow_pickle=False) as baseline,np.load(field,allow_pickle=False) as saved:
        assert set(saved.files)==set(baseline.files)|{'source_stamp_bed_completion_m'}
        delta=saved['source_stamp_bed_completion_m']; mask=delta>0
        assert delta.shape==shape and delta.dtype==np.float64 and np.isfinite(delta).all() and (delta>=0).all()
        expected_changes=sum(r['changed_cells'] for r in report['bed_completion']['rows'])
        assert int(mask.sum())==report['bed_completion']['changed_cells']==expected_changes
        for k in saved.files:
            current=saved[k]
            assert current.shape==shape
            hashed=hashlib.sha256(memoryview(current).cast('B')).hexdigest()
            assert hashed==report['fields'][k]
            verified[k]=hashed
            if k=='source_stamp_bed_completion_m': continue
            prior=baseline[k]; assert prior.dtype==current.dtype
            if k not in ('z_start','ceiling','lone_target'):
                assert hashlib.sha256(memoryview(prior).cast('B')).hexdigest()==hashed,k
            else:
                assert current[~mask].tobytes()==prior[~mask].tobytes(),k
                error=float(np.abs(current[mask]-prior[mask]-delta[mask]).max())
                maximum_increment_error=max(maximum_increment_error,error)
                assert error<1e-9 and np.isfinite(current[mask]).all(),k
                assert np.all(current[mask]<=8424.),k
                changed_fields[k]=int(np.count_nonzero(current[mask]!=prior[mask]))
        assert all(n==expected_changes for n in changed_fields.values())
        for k in ('protect','source_design_fixed','source_fixed_bank','source_bank_active','source_selected_water'):
            assert not np.any(saved[k]&mask),k
        assert np.all(saved['source_cls'][mask]==5)
        assert np.all(saved['u_shape'][mask]>0)
        targets=saved['lone_target']; old_targets=baseline['lone_target']
        for row in report['bed_completion']['rows']:
            y,x=row['source_yx']
            assert abs(targets[y,x]-row['core_target_after_m'])<1e-9
            assert old_targets[y,x]==row['core_target_before_m']
    result=dict(schema='native-source-bed-derivative-readback-v1',passed=True,
        seconds=time.perf_counter()-started,source_tiles=cfg['rollout']['tiles'],
        generation=out.name,source_field_sha256=digest(old),npz_sha256=digest(field),
        unchanged_fields=len(verified)-4,changed_fields=changed_fields,
        maximum_increment_error_m=maximum_increment_error,member_hashes=verified,
        held_water_bank_changes=0,range_changes=0,terrain_complete=False)
    with receipt.open('x',encoding='utf-8') as f:
        json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())


if __name__ == "__main__":
    if "--bed-derivative" in __import__("sys").argv[1:]:
        bed_derivative_main()
    elif "--full-source" in __import__("sys").argv[1:]:
        full_source_main()
    else:
        main()
