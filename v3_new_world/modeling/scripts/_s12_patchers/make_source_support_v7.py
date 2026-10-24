"""Assemble verified native source tiles into the existing Stage C field format.

REUSE CHECK: searched code_inventory.csv, installed source support v1-v6,
Stage C v26, stitch save_tile/read_tile and medium-chain recovery. The Carry
already exists as 1,920 verified tiles; neither rebuilding it nor treating
sample packs as full coverage is allowed. Stage C/D consume one full-sheet
field NPZ, so extend installed support with a disk-backed, checked assembly.
This is not a second runner. See CODE_INTEGRATION_RECORD_2026-10-19.md.
"""
from hashlib import sha256
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "l3_source_support_v6.py"
TARGET = SCRIPTS / "l3_source_support_v7.py"
EXPECTED = "5cef0200c3a4cdf44e81e3375a97b1c07dd6e9f26bb3bc1a70b33692ce98b15a"

APPEND = r'''

import os
import re
import time


def assemble_verified_native_field(reader, contract, partition, legacy_reference,
                                   work_dir, output_npz):
    """Build one full-sheet Stage C NPZ from hashed tiles, with bounded RAM.

    Caller verifies the contract/partition/reference file hashes and chooses a
    new output generation. The work directory is retained for recovery/audit;
    no source tile is changed or deleted. A failed assembly leaves no final
    NPZ. This is a data import, not a terrain growth or fitting operation.
    """
    t0 = time.perf_counter()
    shape = tuple(contract['native_shape_yx'])
    if len(shape) != 2 or min(shape) <= 0 or shape[0] * shape[1] != contract['native_cells']:
        raise ValueError('Native source contract shape')
    if legacy_reference.shape != shape or partition['cls'].shape != shape or partition['lake_id'].shape != shape:
        raise ValueError('Legacy source registration')
    work_dir, output_npz = Path(work_dir), Path(output_npz)
    if work_dir.exists() or output_npz.exists() or output_npz.parent.exists():
        raise ValueError('New work and output generation paths required')
    names = contract['native_roles']
    priority = contract['land_priority_roles']
    core = contract['core_fields']
    requested = list(dict.fromkeys((*names.values(), *priority.values(), *core)))
    work_dir.mkdir(parents=True)
    coverage = np.zeros(shape, dtype=np.bool_)
    maps = None
    schema = None
    count = 0
    wet = island = bank = valley = 0
    for group_number, group_row in enumerate(reader.groups, 1):
        control = json.loads(reader._checked(group_row['producer_control']).read_text(encoding='utf-8'))
        for item in control['tiles']:
            native, box = reader.read(group_number, item['tile_id'], requested)
            y0, y1, x0, x1 = box
            if y1 > shape[0] or x1 > shape[1]:
                raise ValueError('Native tile outside contracted sheet')
            window = np.s_[y0:y1, x0:x1]
            if coverage[window].any():
                raise ValueError('Overlapping native source tiles')
            if (not np.array_equal(native[names['legacy_reference']], legacy_reference[window])
                    or not np.array_equal(native[names['legacy_class']], partition['cls'][window])
                    or not np.array_equal(native[names['legacy_lake_id']], partition['lake_id'][window])):
                raise ValueError('Native tile differs from contracted legacy source')
            tile = attach_verified_land_priority(bind_verified_native_tile(native, names, core),
                                                 native, priority)
            if maps is None:
                schema = {key: value.dtype.str for key, value in tile.items()}
                if any(re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', key) is None for key in schema):
                    raise ValueError('Unsafe native source field key')
                # One sparse file carries every dense array at aligned offsets.
                # This bounds RAM without creating one scratch file per field.
                offsets = {}
                end = 0
                for key, value in tile.items():
                    align = value.dtype.itemsize
                    end = ((end + align - 1) // align) * align
                    offsets[key] = end
                    end += shape[0] * shape[1] * align
                slab = work_dir / 'field.bin'
                with slab.open('wb') as stream:
                    stream.truncate(end)
                maps = {key: np.memmap(slab, mode='r+', dtype=value.dtype,
                                       shape=shape, offset=offsets[key])
                        for key, value in tile.items()}
            if set(tile) != set(maps) or any(tile[k].dtype.str != schema[k] for k in schema):
                raise ValueError('Native source tile schema drift')
            for key, value in tile.items():
                maps[key][window] = value
            coverage[window] = True
            count += 1
            wet += int(tile['source_selected_water'].sum())
            island += int(tile['source_water_island'].sum())
            bank += int(tile['source_bank_active'].sum())
            valley += int(tile['source_valley_active'].sum())
    if maps is None or count != contract['rollout']['tiles'] or not coverage.all():
        raise ValueError('Native source coverage incomplete')
    for value in maps.values():
        value.flush()
    with (work_dir / 'field.bin').open('r+b') as stream:
        os.fsync(stream.fileno())
    output_npz.parent.mkdir(parents=True)
    temporary = work_dir / 'field.tmp.npz'
    with temporary.open('wb') as stream:
        np.savez_compressed(stream, **maps)
        stream.flush()
        os.fsync(stream.fileno())
    # Read every member back and compare cryptographic hashes of its raw bytes.
    # One member is decoded at a time; the 50 arrays are never held in RAM.
    field_hashes = {}
    with np.load(temporary, allow_pickle=False) as archive:
        if set(archive.files) != set(maps):
            raise ValueError('Written Stage C field inventory')
        for key, original in maps.items():
            restored = archive[key]
            if restored.shape != shape or restored.dtype != original.dtype:
                raise ValueError('Written Stage C field registration')
            old_hash = hashlib.sha256(memoryview(original).cast('B')).hexdigest()
            new_hash = hashlib.sha256(memoryview(restored).cast('B')).hexdigest()
            if old_hash != new_hash:
                raise ValueError('Written Stage C field differs from verified tiles')
            field_hashes[key] = new_hash
    os.replace(temporary, output_npz)
    return dict(schema='verified-native-stage-c-import-v1', tiles=count, cells=int(coverage.sum()),
                wet_cells=wet, island_cells=island, bank_cells=bank, valley_cells=valley,
                fields=field_hashes, npz_sha256=_identity(output_npz),
                npz_bytes=output_npz.stat().st_size,
                staging_raw_bytes=sum(v.nbytes for v in maps.values()),
                seconds=round(time.perf_counter() - t0, 3),
                grown_raw_overlaid=False, whole_fits_complete=False,
                terrain_complete=False)
'''


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: support v6 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n") + APPEND
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: support v7 exists with different content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("support v7 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
