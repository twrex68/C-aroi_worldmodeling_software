"""Add a multi-tile review field to the pinned same-line source helper.

The v12 body and its single-tile path remain byte-for-byte as installed.
Only a new opt-in function is appended. Approved Carry tiles are read by the
same verified reader; the field is still review-only and pre-fit.

REUSE CHECK: searched the installed scripts, code inventory and LP failure
record for exact Carry tile assembly. Closest assets are source support v12
(one tile only), Stage C v32 (one-tile selector) and full-native source support
v9 (whole-sheet import). Extend v12 because neither existing branch registers
multiple disjoint review tiles in one bounded field.
"""

import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_source_support_v12.py"
TARGET = HERE / "l3_source_support_v13.py"
EXPECTED = "78b739e4c1494c4d0bd7abb9c0275d109a040abe3c4c46f4e76752b32c93a1be"

APPEND = r'''


def assemble_verified_native_windows_field(reader, contract, partition,
                                           legacy_reference, base_field_path,
                                           work_dir, output_npz, selections,
                                           max_output_bytes):
    """Build one review-only full-grid field for disjoint exact Carry tiles.

    v12's single-tile function stays unchanged. This opt-in path amortizes the
    full-grid context copy across bounded qualification cases. Each allowed
    driver window and each tile's selected-member hashes remain explicit.
    """
    import zipfile

    t0 = time.perf_counter()
    shape = tuple(contract['native_shape_yx'])
    if (len(shape) != 2 or shape[0] * shape[1] != contract['native_cells']
            or legacy_reference.shape != shape
            or partition['cls'].shape != shape
            or partition['lake_id'].shape != shape):
        raise ValueError('Native windows shape and legacy registration')
    if not isinstance(selections, (list, tuple)) or len(selections) < 2:
        raise ValueError('At least two selected verified windows required')
    if not isinstance(max_output_bytes, int) or max_output_bytes <= 0:
        raise ValueError('Positive window output limit required')
    base_field_path = Path(base_field_path)
    output_npz = Path(output_npz)
    work_dir = Path(work_dir)
    if work_dir.exists() or output_npz.exists() or output_npz.parent.exists():
        raise ValueError('Fresh windows work/output paths required')

    names = contract['native_roles']
    priority = contract['land_priority_roles']
    core = contract['core_fields']
    requested = list(dict.fromkeys((*names.values(), *priority.values(), *core)))
    part_cls = partition['cls']
    part_lake = partition['lake_id']
    tiles = []
    seen = set()
    for group_number, tile_id in selections:
        if (group_number, tile_id) in seen:
            raise ValueError('Duplicate verified native window')
        seen.add((group_number, tile_id))
        native, box = reader.read(group_number, tile_id, requested)
        y0, y1, x0, x1 = box
        if y0 < 0 or x0 < 0 or y1 > shape[0] or x1 > shape[1]:
            raise ValueError('Verified native window outside sheet')
        for prior in tiles:
            py0, py1, px0, px1 = prior['box']
            if y0 < py1 and py0 < y1 and x0 < px1 and px0 < x1:
                raise ValueError('Overlapping verified native windows')
        win = np.s_[y0:y1, x0:x1]
        if (not np.array_equal(native[names['legacy_reference']], legacy_reference[win])
                or not np.array_equal(native[names['legacy_class']], part_cls[win])
                or not np.array_equal(native[names['legacy_lake_id']], part_lake[win])):
            raise ValueError('Verified tile differs from original partition/reference')
        tile = attach_verified_land_priority(
            bind_verified_native_tile(native, names, core), native, priority)
        tiles.append(dict(group_number=group_number, tile_id=tile_id,
                          box=box, win=win, fields=tile))
    first = tiles[0]['fields']
    for record in tiles[1:]:
        if set(record['fields']) != set(first):
            raise ValueError('Verified tile field inventory differs')
        for key in first:
            if record['fields'][key].dtype != first[key].dtype:
                raise ValueError('Verified tile field dtype differs: ' + key)

    with np.load(base_field_path, allow_pickle=False) as base:
        base_keys = set(base.files)
        if base_keys != set(core) | {'protect', 'outlets'}:
            raise ValueError('Base Stage C field inventory differs from source core')
        if not base_keys.issubset(first):
            raise ValueError('Verified tile field inventory')
        for key in base.files:
            if (base[key].shape != shape or
                    not np.can_cast(base[key].dtype, first[key].dtype, casting='safe')):
                raise ValueError('Base Stage C field registration: ' + key)
        work_dir.mkdir(parents=True)
        temporary = work_dir / 'windows_field.tmp.npz'
        with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED,
                             compresslevel=6, allowZip64=True) as archive:
            for key in first:
                if key in base_keys:
                    full = base[key]
                elif key in ('source_cls', 'source_legacy_cls'):
                    full = part_cls.copy()
                elif key in ('source_lake_id', 'source_legacy_lake_id'):
                    full = part_lake.copy()
                elif key == 'source_legacy_outlets':
                    full = base['outlets']
                elif key == 'source_design_target_m':
                    full = np.zeros(shape, dtype=first[key].dtype)
                elif key == 'source_minimum_land_height_m':
                    full = np.full(shape, -np.inf, dtype=first[key].dtype)
                else:
                    full = np.zeros(shape, dtype=first[key].dtype)
                if not np.can_cast(full.dtype, first[key].dtype, casting='safe'):
                    raise ValueError('Unsafe windows field dtype: ' + key)
                if full.dtype != first[key].dtype:
                    full = full.astype(first[key].dtype)
                for record in tiles:
                    full[record['win']] = record['fields'][key]
                with archive.open(key + '.npy', 'w', force_zip64=True) as member:
                    np.save(member, full, allow_pickle=False)
                if temporary.stat().st_size > max_output_bytes:
                    raise ValueError('Review windows field exceeds output limit')
                del full
        if temporary.stat().st_size > max_output_bytes:
            raise ValueError('Review windows field exceeds output limit')
        with temporary.open('r+b') as stream:
            stream.flush()
            os.fsync(stream.fileno())

    for record in tiles:
        record['member_hashes'] = {}
    with np.load(temporary, allow_pickle=False) as written:
        if set(written.files) != set(first):
            raise ValueError('Written review windows field inventory')
        for key in first:
            actual = written[key]
            if actual.shape != shape or actual.dtype != first[key].dtype:
                raise ValueError('Written review windows field registration')
            for record in tiles:
                original = record['fields'][key]
                digest = hashlib.sha256(memoryview(np.ascontiguousarray(actual[record['win']])).cast('B')).hexdigest()
                expected = hashlib.sha256(memoryview(np.ascontiguousarray(original)).cast('B')).hexdigest()
                if digest != expected:
                    raise ValueError('Written review window differs from verified source: ' + key)
                record['member_hashes'][key] = digest
    output_npz.parent.mkdir(parents=True)
    os.replace(temporary, output_npz)
    field_hash = _identity(output_npz)
    field_bytes = output_npz.stat().st_size
    windows = []
    for record in tiles:
        y0, y1, x0, x1 = record['box']
        tile = record['fields']
        windows.append(dict(schema='verified-native-window-field-v1',
                            group_number=record['group_number'],
                            tile_id=record['tile_id'], native_bbox=list(record['box']),
                            window_yxhw=[y0, x0, y1 - y0, x1 - x0],
                            fields=len(tile),
                            wet_cells=int(tile['source_selected_water'].sum()),
                            island_cells=int(tile['source_water_island'].sum()),
                            bank_cells=int(tile['source_bank_active'].sum()),
                            field_sha256=field_hash, field_bytes=field_bytes,
                            selected_member_sha256=record['member_hashes'],
                            source_pre_fit=True, terrain_complete=False,
                            valid_only_for_exact_window=True))
    return dict(schema='verified-native-windows-field-v1',
                windows=windows, field_sha256=field_hash,
                field_bytes=field_bytes,
                seconds=round(time.perf_counter() - t0, 3),
                source_pre_fit=True, terrain_complete=False,
                valid_only_for_registered_windows=True)
'''


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: source-support v12 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    if "def assemble_verified_native_windows_field(" in body:
        raise SystemExit("REFUSED: multi-window function already present")
    body += APPEND
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: source-support v13 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: source-support v13 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: source-support v13 final readback")
    print("source-support v13 sha256", hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
