"""Add both bankward vessel-scale strips to the four northern inland cargo legs."""
import argparse
import json
import os
import tempfile
import traceback
from pathlib import Path

import numpy as np

from world_model.lp_north_waterway import load_north, north_sections
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
POLICY = HERE.parent / 'rg28/EXTERNAL_RETENTION.json'
LEGS = (0, 2, 3, 4)
PREFIX = 'water/inland/flanks-v1/'


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def options():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('out', 'work', 'root'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    args.work.mkdir(parents=True, exist_ok=True)
    return args


def dispatch(worker):
    args = options()
    try:
        worker(args)
    except Exception:
        (args.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise


def input_strip(store, chunk):
    manifest = store / chunk['release']
    assert file_identity(manifest)['sha256'] == chunk['release_sha256']
    expected = load_json(manifest)['files'][chunk['file']]
    assert file_identity(store / chunk['file']) == expected
    return np.load(store / chunk['file'], allow_pickle=False)


def compare_faces(fields, central, rows):
    for key in ('stage_m', 'bed_m', 'native_y', 'native_x', 'source_water', 'wet', 'named_lake_id'):
        face = central[key][rows][:, [0, -1]]
        other = fields[key][:, [60, 61]]
        if face.dtype.kind == 'f':
            np.testing.assert_allclose(other, face, atol=1e-8, rtol=0)
        else:
            np.testing.assert_array_equal(other, face)


def publish_files(root, name, files, summary, policy, work):
    return publish(root, name, {key: (p, file_identity(p)) for key, p in files.items()}, summary, policy, work)


def main(args):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=data)
    policy = load_json(POLICY)
    store = Path(policy['destination'])
    index = load_json(store / 'restart/inland/index.json')
    courses = load_north(data)
    fixture = args.work.parent.name.startswith('fixtures_')
    records = []
    for leg in LEGS:
        label = f'north{leg}'
        for chunk in index['reaches'][label]['chunks']:
            first, stop = chunk['stations']
            if fixture and first:
                continue
            with input_strip(store, chunk) as central:
                if fixture:
                    for size in (16, 79):
                        f = north_sections(courses[leg], first, first + size, outer_flanks=True)
                        compare_faces(f, central, slice(0, size))
                        g = north_sections(courses[leg], first + 4, first + 12, outer_flanks=True)
                        for key, values in g.items():
                            expected = f[key] if key == 'offset_m' else f[key][4:12]
                            np.testing.assert_allclose(values, expected, rtol=0, atol=1e-8)
                        records.append(dict(leg=label, rows=size, wet=int(f['wet'].sum())))
                    continue
                # Maintain small working sets with the same signed planetary transform
                # and common northern stage used by the existing central fairway.
                groups = []
                for start in range(first, stop, 256):
                    end = min(stop, start + 256)
                    f = north_sections(courses[leg], start, end, outer_flanks=True)
                    groups.append(f)
                fields = {k: (groups[0][k] if k == 'offset_m' else np.concatenate([g[k] for g in groups]))
                          for k in groups[0]}
                del groups
                compare_faces(fields, central, slice(None))
            assert np.array_equal(np.flatnonzero(np.diff(fields['offset_m']) != 50), [60])
            new = np.r_[0:60, 62:122]
            wet = fields['wet'][:, new]
            unsupported = fields['source_water'][:, new] & ~wet
            bed = fields['bed_m'][:, new]
            stage = fields['stage_m'][:, new]
            assert np.array_equal(wet, np.isfinite(bed)) and np.array_equal(wet, np.isfinite(stage))
            assert (stage[wet] >= bed[wet]).all()
            summary = dict(reach=label, first=first, stop=stop, spacing_m=50, inner_face_m=4000,
                           outer_edge_m=7000, additional_positions=wet.size, additional_wet=int(wet.sum()),
                           unresolved_wet=int(unsupported.sum()), common_face_count=2*(stop-first))
            with tempfile.TemporaryDirectory(dir=args.work) as folder:
                tile = Path(folder) / 'tile.npz'
                np.savez_compressed(tile, **fields)
                name = f'{PREFIX}{label}/{first:05d}-{stop:05d}.npz'
                release = publish_files(store, f'inland-flanks-v1-{label}-{first:05d}', {name: tile},
                                        summary, policy, args.work)
            records.append(dict(**summary, file=name, source_chunk=chunk,
                                release=release['manifest'], sha256=release['sha256']))
    if fixture:
        save(args.out / 'FIXTURES.json', dict(status='PASS', fixtures=records))
        return
    summary = dict(schema='lp-northern-channel-flanks-v1', legs=list(LEGS), original_half_span_m=4000,
                   new_half_span_m=7000, grid_m=50, station_rows=sum(r['stop']-r['first'] for r in records),
                   new_wet_observations=sum(r['additional_wet'] for r in records),
                   new_section_positions=sum(r['additional_positions'] for r in records),
                   unsupported_mapped_water=sum(r['unresolved_wet'] for r in records),
                   surface='Source wet mask, signed lake depth priority, common absolute guide stage. Section samples can overlap in a bend.',
                   registry_sha256=declared.record()['registry_sha256'], producer=file_identity(HERE/'extension.py'),
                   waterway_code=file_identity(HERE.parents[1]/'lp_north_waterway.py'), chunks=records)
    meta = args.work / 'flanks.json'
    save(meta, summary)
    dest = 'restart/inland/northern-flanks-v1.json'
    release = publish_files(store, 'inland-northern-flanks-v1', {dest: meta},
                            {k:v for k,v in summary.items() if k!='chunks'} | dict(index=dest), policy, args.work)
    save(args.out / 'PUBLISHED.json', dict(status='PASS', index=dest, release=release,
                                           wet=summary['new_wet_observations'], rows=summary['station_rows']))


if __name__ == '__main__':
    dispatch(main)
