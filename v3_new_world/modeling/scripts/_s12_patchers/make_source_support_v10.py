"""Add a review-only globally aligned verified tile overlay to source support.

REUSE CHECK: searched the code inventory, l3_source_support_v9 and the old
build_source_carry_window_example_v1. The old builder uses a superseded sampled
pack and imports across trees. v9 already verifies Carry tiles and binds all
50 Stage C fields; extend it, preserving its original body byte for byte.
"""
import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_source_support_v9.py"
TARGET = HERE / "l3_source_support_v10.py"
EXPECTED = "e8c59136ea965703993195273a5f8583dacd82016811139c12e549c61e900207"

ADDITION = r'''


def assemble_verified_native_window_field(reader, contract, partition,
                                          legacy_reference, base_field_path,
                                          work_dir, output_npz, group_number,
                                          tile_id, max_output_bytes):
    """Make a review-only full-grid NPZ with one exact verified source tile.

    The surrounding ordinary Stage C arrays come from an explicitly hash-bound
    previous field. Source channels outside the selected tile are placeholders;
    the associated table MUST restrict a driver to the tile's global bbox.
    This does not assemble or approve a complete native Stage C generation.
    """
    import zipfile

    t0 = time.perf_counter()
    shape = tuple(contract['native_shape_yx'])
    if (len(shape) != 2 or shape[0] * shape[1] != contract['native_cells']
            or legacy_reference.shape != shape
            or partition['cls'].shape != shape
            or partition['lake_id'].shape != shape):
        raise ValueError('Native window shape and legacy registration')
    names = contract['native_roles']
    priority = contract['land_priority_roles']
    core = contract['core_fields']
    requested = list(dict.fromkeys((*names.values(), *priority.values(), *core)))
    native, box = reader.read(group_number, tile_id, requested)
    y0, y1, x0, x1 = box
    if y1 > shape[0] or x1 > shape[1]:
        raise ValueError('Verified native window outside sheet')
    win = np.s_[y0:y1, x0:x1]
    part_cls = partition['cls']
    part_lake = partition['lake_id']
    if (not np.array_equal(native[names['legacy_reference']], legacy_reference[win])
            or not np.array_equal(native[names['legacy_class']], part_cls[win])
            or not np.array_equal(native[names['legacy_lake_id']], part_lake[win])):
        raise ValueError('Verified tile differs from original partition/reference')
    tile = attach_verified_land_priority(
        bind_verified_native_tile(native, names, core), native, priority)
    base_field_path = Path(base_field_path)
    output_npz = Path(output_npz)
    work_dir = Path(work_dir)
    if work_dir.exists() or output_npz.exists() or output_npz.parent.exists():
        raise ValueError('Fresh window work/output paths required')
    if not isinstance(max_output_bytes, int) or max_output_bytes <= 0:
        raise ValueError('Positive window output limit required')
    with np.load(base_field_path, allow_pickle=False) as base:
        base_keys = set(base.files)
        if base_keys != set(core) | {'protect', 'outlets'}:
            raise ValueError('Base Stage C field inventory differs from source core')
        if not base_keys.issubset(tile):
            raise ValueError('Verified tile field inventory')
        for key in base.files:
            if base[key].shape != shape or base[key].dtype != tile[key].dtype:
                raise ValueError('Base Stage C field registration: ' + key)
        work_dir.mkdir(parents=True)
        temporary = work_dir / 'window_field.tmp.npz'
        with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED,
                             compresslevel=6, allowZip64=True) as archive:
            for key in tile:
                if key in base_keys:
                    full = base[key]
                elif key in ('source_cls', 'source_legacy_cls'):
                    full = part_cls.copy()
                elif key in ('source_lake_id', 'source_legacy_lake_id'):
                    full = part_lake.copy()
                elif key == 'source_legacy_outlets':
                    full = base['outlets']
                elif key == 'source_design_target_m':
                    full = base['z_start']
                elif key == 'source_minimum_land_height_m':
                    full = np.full(shape, -np.inf, dtype=tile[key].dtype)
                else:
                    full = np.zeros(shape, dtype=tile[key].dtype)
                if full.dtype != tile[key].dtype:
                    raise ValueError('Window field dtype mismatch: ' + key)
                full[win] = tile[key]
                with archive.open(key + '.npy', 'w', force_zip64=True) as member:
                    np.save(member, full, allow_pickle=False)
                if temporary.stat().st_size > max_output_bytes:
                    raise ValueError('Review window field exceeds output limit')
                del full
        if temporary.stat().st_size > max_output_bytes:
            raise ValueError('Review window field exceeds output limit')
        with temporary.open('r+b') as stream:
            stream.flush()
            os.fsync(stream.fileno())
    # Check every selected member after the durable write, before publication.
    member_hashes = {}
    with np.load(temporary, allow_pickle=False) as written:
        if set(written.files) != set(tile):
            raise ValueError('Written review window field inventory')
        for key, original in tile.items():
            actual = written[key]
            if actual.shape != shape or actual.dtype != original.dtype:
                raise ValueError('Written review window field registration')
            digest = hashlib.sha256(memoryview(np.ascontiguousarray(actual[win])).cast('B')).hexdigest()
            expected = hashlib.sha256(memoryview(np.ascontiguousarray(original)).cast('B')).hexdigest()
            if digest != expected:
                raise ValueError('Written review window differs from verified source: ' + key)
            member_hashes[key] = digest
    output_npz.parent.mkdir(parents=True)
    os.replace(temporary, output_npz)
    return dict(schema='verified-native-window-field-v1', group_number=group_number,
                tile_id=tile_id, native_bbox=list(box),
                window_yxhw=[y0, x0, y1 - y0, x1 - x0], fields=len(tile),
                wet_cells=int(tile['source_selected_water'].sum()),
                island_cells=int(tile['source_water_island'].sum()),
                bank_cells=int(tile['source_bank_active'].sum()),
                field_sha256=_identity(output_npz),
                field_bytes=output_npz.stat().st_size,
                selected_member_sha256=member_hashes,
                seconds=round(time.perf_counter() - t0, 3),
                source_pre_fit=True, terrain_complete=False,
                valid_only_for_exact_window=True)
'''


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: source-support v9 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n") + ADDITION
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: v10 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: v10 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: v10 final readback")
    print("source-support v10 sha256", hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
