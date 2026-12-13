"""Read back the final analytical terrain exports and compare physical extents."""

import argparse
import json
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image

from world_model.obligations import declared
from world_model.safe_io import file_identity, write_new_json


ROUND = Path('F:/LP-terrain/ChatGPT/world_model/evidence/as95')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root', 'work', 'out'):
        parser.add_argument(f'--{key}', type=Path, required=True)
    args = parser.parse_args()
    scope = declared.record()['declaration']
    assert scope['kind'] == 'manufactured_fixture' and scope['no_world_region']
    args.work.mkdir()
    args.out.mkdir()

    latest = ROUND / 'build_r3' / 'out'
    specification = json.loads((latest / 'BUILD.json').read_text('utf-8'))
    for name, identity in specification['outputs'].items():
        assert file_identity(latest / name) == identity, name

    fields = {}
    results = []
    for size in (401, 601):
        stem = f'alpine-{size}'
        with np.load(latest / f'{stem}.npz', allow_pickle=False) as stored:
            coords = stored['coordinate_m']
            z = stored['elevation_m']
            structural = stored['structural_m']
        assert z.shape == structural.shape == (size, size)
        assert np.isfinite(z).all() and np.isfinite(structural).all()
        assert np.array_equal(np.diff(coords), np.full(size - 1, 50))
        with rasterio.open(latest / f'{stem}-elevation.tif') as dem:
            assert np.array_equal(dem.read(1), z[::-1].astype(np.float32))
            assert dem.xy(0, 0) == (coords[0], coords[-1])
            assert dem.xy(size - 1, size - 1) == (coords[-1], coords[0])
            assert dem.res == (50, 50) and not dem.crs
        with rasterio.open(latest / f'{stem}-rgb.tif') as rgb:
            assert rgb.shape == (size, size) and rgb.count == 3 and rgb.res == (50, 50)
            assert np.unique(rgb.read()[0]).size > 30

        for kind in ('plan', 'oblique', 'profiles', 'structure'):
            with Image.open(latest / f'{stem}-{kind}.png') as plate:
                assert plate.width > 500 and plate.height > 500
                plate.verify()
        fields[size] = z
        sample_rows = []
        for north, center in ((3450, 4000), (-4050, 5900), (7400, 4250)):
            row = np.flatnonzero(coords == north)[0]
            col = np.flatnonzero(coords == center)[0]
            values = z[row, col + np.array([-24, -16, -8, 0, 8, 16, 24])]
            sample_rows.append({'north_m': north, 'center_east_m': center,
                                'east_offsets_m': [-1200, -800, -400, 0, 400, 800, 1200],
                                'elevation_m': values.tolist()})
        results.append({'size': size, 'exact_float32_raster': True, 'finite': True,
                        'native_centers': True, 'shape_sections': sample_rows})

    delta = np.abs(fields[601][100:-100, 100:-100] - fields[401])
    assert float(delta.max()) == specification['extent_overlap_max_abs_m']
    assert float(delta[5:-5, 5:-5].max()) == specification['extent_overlap_250m_inside_max_abs_m']
    for axis, curve in specification['resolved_valley_profiles'].items():
        assert np.all(np.diff(curve['station_m']) > 0), axis
        assert np.all(np.diff(curve['stage_m']) < 0), axis

    owners = []
    for number in (1, 2, 3):
        job = f'build_r{number}'
        receipt_path = ROUND / f'{job}_owner.result.json'
        receipt = json.loads(receipt_path.read_text('utf-8'))
        assert receipt['state'] == 'WORKER_EXITED' and receipt['exit_code'] == 0
        assert receipt['accounting']['active_processes'] == 0
        owners.append({'job': job, 'elapsed_s': receipt['elapsed_seconds'],
                       'output_bytes': receipt['logical_output_bytes'],
                       'receipt': file_identity(receipt_path)})
    write_new_json(args.out / 'VERIFIED.json', {
        'status': 'EXPORT_AND_FIXTURE_READBACK_PASSED',
        'production_allowed': False,
        'complete_manufactured_fixtures': results,
        'overlap_max_abs_m': float(delta.max()),
        'overlap_250m_inside_max_abs_m': float(delta[5:-5, 5:-5].max()),
        'fitted_axis_controls_strictly_descending': True,
        'owner_receipts': owners,
    })


if __name__ == '__main__':
    main()
