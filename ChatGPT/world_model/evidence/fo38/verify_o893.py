"""Independently reopen both o893 coast charts and trace their saved marine connection."""
import os
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import rasterio
from scipy import ndimage as nd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'fa33'))
from build import NATIVE, NO, previous
from cearoi_native_geom_v1 import NativeTransform
from chart import inverse
from fine import District
from regional_support import shelf
from sites import APPROVED, FRAME, MASTER, SIZE, STORE, dispatch, save, signed_profiles
from world_model.evidence.fa33.check import routes
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

BOX = [798, 1465, 861, 1601]


def shoreline_steps(bed, wet, dry):
    crossings = []
    for axis in (0, 1):
        heights = np.moveaxis(bed, axis, 0)
        water = np.moveaxis(wet, axis, 0)
        ground = np.moveaxis(dry, axis, 0)
        face = (water[1:] & ground[:-1]) | (water[:-1] & ground[1:])
        crossings.extend(np.abs(heights[1:][face] - heights[:-1][face]))
    return dict(count=len(crossings), p95_m=float(np.percentile(crossings, 95)),
        max_m=float(np.max(crossings)))


def check_chart(record, assets, manifest, tf, district, profile, plan):
    for path in assets.values():
        assert file_identity(STORE / path) == manifest['files'][path]
    with (
        rasterio.open(STORE/assets['terrain']) as canvas,
        rasterio.open(STORE/MASTER) as master,
        rasterio.open(load_json(APPROVED)['terrain']) as reviewed,
        np.load(STORE/assets['ownership']) as masks,
    ):
        assert canvas.crs == master.crs and canvas.res == (50., 50.)
        assert canvas.count == 2 and list(canvas.shape) == record['output_shape']
        assert [str(v) for v in canvas.nodatavals] == [str(NO), str(NO)]
        z, stage = canvas.read()
        valid, wet = z != NO, stage != NO
        assert np.all(valid[wet]) and np.all(z[wet] < 0.) and np.all(stage[wet] == 0.)
        dry = valid & ~wet
        assert np.all(z[dry] > 0.)
        affine = canvas.transform
        base = previous(master, affine, canvas.shape)
        old_stage = previous(reviewed, affine, canvas.shape)
        shelf_pair = shelf(STORE, affine, canvas.shape, canvas.crs)
        shelf_cells = shelf_pair[0] != NO
        base[:, shelf_cells] = shelf_pair[:, shelf_cells]
        ref = old_stage[0] != NO
        fixed = (base[0] != NO) & ~ref & ~masks['ordinary_released']
        target = np.stack((z, stage))
        np.testing.assert_array_equal(target[:, fixed | shelf_cells], base[:, fixed | shelf_cells])
        np.testing.assert_array_equal(target[:, ref], old_stage[:, ref])
        pins = masks['drawn_pins']
        np.testing.assert_array_equal(target[:, pins], base[:, pins])
        north_land, detail = district.window(affine, canvas.shape)
        assert not np.any(north_land & detail & ~valid)
        r, c = np.indices(canvas.shape)
        x, y = affine * (c+.5, r+.5)
        lat, lon = inverse(-y/50., x/50.)
        centre = np.array(tf.latlon(0, 0))
        step = np.array(tf.latlon(1, 1)) - centre
        iy = np.rint((lat-centre[0])/step[0]).astype(int)
        ix = np.rint((lon-centre[1])/step[1]).astype(int)
        native_marine = (district.native[iy, ix] <= 1) & (district.lakes[iy, ix] == 0)
        rim = (r == 0) | (r == canvas.height-1) | (c == 0) | (c == canvas.width-1)
        sea = rim & wet & native_marine
        sea_water = nd.binary_propagation(sea, mask=wet)
        proven = nd.binary_propagation(sea | (wet & (base[1] == 0.)), mask=wet)
        assert not np.any(wet & ~proven)
        yy, xx = np.array(record['cells_missing_in_expanded_predecessor']).T
        assert np.all(valid[yy, xx])
        assert np.all(sea_water[yy[wet[yy, xx]], xx[wet[yy, xx]]])
        newly_supported = masks['new_coastal_water'] & wet
        assert np.all(sea_water[newly_supported])
        measured = routes(plan, SimpleNamespace(transform=affine), target[:, :SIZE, :SIZE],
            base[:, :SIZE, :SIZE], profile, tf)
        previous_cells = base[0] != NO
        prior_changed = previous_cells & np.any(target != base, axis=0)
        return target, dict(valid_elevations=int(valid.sum()), native_dry=int(dry.sum()), marine_water=int(wet.sum()),
            exact_previous=int(fixed.sum()), exact_F3=int(ref.sum()), exact_R13_shelf=int(shelf_cells.sum()),
            exact_drawn_cells=int(pins.sum()), ordinary_previous_cells_regraded=int(prior_changed.sum()),
            recovered_core_gap_beds_m=z[yy, xx].tolist(), recovered_core_gap_stages_m=stage[yy, xx].tolist(),
            seam_cells_with_native_sea=int(sea.sum()), newly_supported_wet_connected=int(newly_supported.sum()),
            unresolved_detailed_cells=0, branch_and_trunk=measured, shoreline_steps_50m=shoreline_steps(z, wet, dry))


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', BOX, root=root)
    notes = (load_json(p) for p in sorted(HERE.glob('coast_r*/out/COAST.json'), reverse=True))
    note = next(item for item in notes if item['status'] == 'PASS')
    assert note['status'] == 'PASS' and note['registry'] == declared.record()['registry_sha256']
    declared.require_inside('lp', note['native_bounds'], root=root)
    manifest = load_json(STORE/note['release'])
    assert file_identity(STORE/note['receipt']) == manifest['files'][note['receipt']]
    record = load_json(STORE/note['receipt'])
    assert record == {k: v for k, v in note.items() if k != 'release'}
    plan = load_json(HERE.parent/'fa33/sites_r2/out/SITES.json')
    entry = next(item for item in plan['queue'] if item['tile'] == record['source_tile'])
    tf = NativeTransform.from_json(root/FRAME)
    profile = signed_profiles()
    with np.load(root/NATIVE) as native:
        district = District(root, tf, native['cls'], native['lake_id'])
    data, proofs = zip(*(check_chart(record, assets, manifest, tf, district, profile, entry)
        for assets in record['files'].values()), strict=True)
    known = data[0][0] != NO
    np.testing.assert_array_equal(data[0][1], data[1][1])
    np.testing.assert_array_equal(known, data[1][0] != NO)
    difference = np.abs(data[0][0, known] - data[1][0, known])
    assert difference.size == record['comparison']['common_numeric_cells']
    assert float(difference.max()) == record['comparison']['maximum_height_difference_m']
    results = dict(status='PASS', registry=note['registry'], branch=note['branch'], source_release=note['release'],
        both_pitch_m=50., checks=dict(zip(record['files'], proofs, strict=True)),
        exact_coverage_and_stages=True, maximum_interfit_bed_difference_m=float(difference.max()))
    save(args.out/'VERIFIED.json', results)


if __name__ == '__main__':
    dispatch(main)
