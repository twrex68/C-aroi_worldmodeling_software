"""Construct and join the o893 coast and branch on two bounded terrain charts."""
import math
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace

import numpy as np
import rasterio
from scipy import ndimage as nd

from coast_form import fit
from build import HALO, NATIVE, NO, SIZE, write
from cearoi_native_geom_v1 import NativeTransform
from chart import inverse
from fine import FineGeography, constrain
from regional_support import shelf
from sites import APPROVED, FRAME, MASTER, POLICY, STORE, dispatch, save, signed_profiles, verify_production_inputs
from world_model.evidence.fa33.check import routes
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
KEY = (-48, -112)
BOX = [798, 1465, 861, 1601]
WIDTHS = (640, 800)
OUTPUT = 384


def check_extent(tf, root):
    width = max(WIDTHS)
    r = (KEY[0]*SIZE + np.arange(-HALO, width+HALO) + .5)[:, None]
    c = (KEY[1]*SIZE + np.arange(-HALO, width+HALO) + .5)[None, :]
    lat, lon = inverse(*np.broadcast_arrays(r, c))
    y0, x0 = tf.latlon(0, 0)
    y1, x1 = tf.latlon(1, 1)
    ny, nx = (lat-y0)/(y1-y0), (lon-x0)/(x1-x0)
    bounds = [math.floor(ny.min())-12, math.floor(nx.min())-12,
        math.floor(ny.max())+14, math.floor(nx.max())+14]
    declared.require_inside('lp', bounds, root=root)
    return bounds


def connections(wet, old, seeds):
    labels, _ = nd.label(wet)
    boundary = np.zeros_like(wet)
    boundary[[0, -1]] = True
    boundary[:, [0, -1]] = True
    signed = np.unique(labels[old & wet])
    seaward = np.unique(labels[boundary & seeds & wet])
    exits = np.union1d(signed, seaward)
    return np.isin(labels, exits[exits > 0]), np.isin(labels, seaward[seaward > 0])


def test_one(width, geo, master, reviewed, site, profiles, holes):
    built, reason = fit(geo, master, reviewed, KEY, width, OUTPUT)
    if built is None:
        return None, dict(width=width, status='HOLD', reason=reason)
    from build import previous
    data, affine, metrics, masks = built
    land, district = geo.d110.window(affine, data.shape[1:])
    prior = previous(master, affine, data.shape[1:])
    reference = previous(reviewed, affine, data.shape[1:])
    outer = shelf(STORE, affine, data.shape[1:], master.crs)
    shelf_cells = outer[0] != NO
    prior[:, shelf_cells] = outer[:, shelf_cells]
    constrain(data, prior, reference, land & ~district, metrics, masks)
    known = data[0] != NO
    wet = data[1] != NO
    assert np.all(known[wet]) and np.all(data[1, wet] == 0.) and np.all(data[0, wet] < 0.)
    assert np.all(data[0, known & ~wet] > 0.)
    np.testing.assert_array_equal(data[:, masks['fixed'] | shelf_cells], prior[:, masks['fixed'] | shelf_cells])
    ref = reference[0] != NO
    np.testing.assert_array_equal(data[:, ref], reference[:, ref])
    connected, on_open_sea = connections(wet, prior[1] == 0., masks['native_marine_seed'])
    missing = land & district & ~known
    face = wet & masks['new_coastal_water']
    controlled = routes(site, SimpleNamespace(transform=affine), data[:, :SIZE, :SIZE],
        prior[:, :SIZE, :SIZE], profiles, geo.tf)
    yr, xr = holes.T
    resolved = known[yr, xr]
    settled = data[:, yr, xr]
    case = dict(width_cells=width, chart_km=width*.05, fixed_predecessor=int(masks['fixed'].sum()),
        fixed_R13_shelf=int(shelf_cells.sum()), fixed_R13_shelf_halo=metrics['retained_shelf_halo_cells'],
        fixed_approved_F3=int(ref.sum()),
        known_cells=int(known.sum()), unbuilt=int((~known).sum()), core_detailed_missing=int(missing[:SIZE, :SIZE].sum()),
        export_detailed_missing=int(missing.sum()), connected_face_water=int((face & connected).sum()),
        face_water_open_sea=int((face & on_open_sea).sum()), unsupported_wet=int((wet & ~connected).sum()),
        recovered_gap_cells=int(resolved.sum()), former_gap_bed_m=settled[0].tolist(), former_gap_stage_m=settled[1].tolist(),
        previous_routes=controlled)
    approved = not (case['export_detailed_missing'] or case['unsupported_wet']) and resolved.all() and face.any()
    case['status'] = 'PASS' if approved else 'HOLD'
    masks.update(known=known, wet=wet, registered_land=land, detailed_district=district, open_sea=on_open_sea)
    return (data, affine, masks), case


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', BOX, root=root)
    transform = NativeTransform.from_json(root / FRAME)
    bounds = check_extent(transform, root)
    registered = load_json(HERE.parent / 'fa33/sites_r2/out/SITES.json')
    verify_production_inputs(registered)
    plan = next(item for item in registered['queue'] if tuple(item['tile']) == KEY)
    assert plan['branch'] == 'LP_branch_o893'
    old_diagnosis = HERE.parent / 'fb37/diagnose_r1/out/DIAGNOSIS.json'
    earlier = load_json(old_diagnosis)
    holes = np.array(earlier['wide_missing'])
    assert holes.shape == (11, 2)
    registry = declared.record()['registry_sha256']
    assert earlier['registry'] == registry
    profiles = signed_profiles()
    geo = FineGeography(root, profiles)
    overlaps = [i for i, (y0,x0,y1,x1) in enumerate(geo.special, 1)
        if y0 < bounds[2] and y1 >= bounds[0] and x0 < bounds[3] and x1 >= bounds[1]]
    report = dict(status='HOLD', source_tile=list(KEY), branch=plan['branch'], registry=registry,
        native_bounds=bounds, output_shape=[OUTPUT, OUTPUT], cells_missing_in_expanded_predecessor=holes.tolist(),
        source_diagnosis=file_identity(old_diagnosis), native_partition=NATIVE, R13_mouth_overlap=overlaps, fits=[])
    outputs = []
    with rasterio.open(STORE / MASTER) as master, rasterio.open(load_json(APPROVED)['terrain']) as reviewed:
        crs = master.crs
        for width in WIDTHS:
            result, case = test_one(width, geo, master, reviewed, plan, profiles, holes)
            report['fits'].append(case)
            outputs.append(result)
    if all(item is not None for item in outputs):
        a, b = outputs
        known = a[2]['known'] & b[2]['known']
        stable = np.array_equal(a[2]['known'], b[2]['known']) and np.array_equal(a[2]['wet'], b[2]['wet'])
        compare = np.abs(a[0][0, known] - b[0][0, known])
        report['comparison'] = dict(common_numeric_cells=int(known.sum()), same_coverage_and_shore=stable,
            bed_height_RMSE_m=float(np.sqrt(np.mean(compare**2))), maximum_height_difference_m=float(compare.max()))
        if stable and all(case['status'] == 'PASS' for case in report['fits']):
            report['status'] = 'PASS'
    if report['status'] != 'PASS':
        save(args.out / 'COAST.json', report)
        return

    with tempfile.TemporaryDirectory(dir=args.work) as scratch:
        folder = Path(scratch)
        assets = {}
        for width, output in zip(WIDTHS, outputs, strict=True):
            z, affine, masks = output
            path = folder / f'coast-{width}.tif'
            write(path, z, crs, affine)
            with rasterio.open(path) as ds:
                np.testing.assert_array_equal(ds.read(), z)
            mask = folder / f'coast-{width}.npz'
            np.savez_compressed(mask, **masks)
            assets[str(width)] = (path, mask)
        report['support_producer'] = file_identity(HERE / 'coast_form.py')
        report['worker'] = file_identity(Path(__file__))
        token = 'fo38-o893-'+file_identity(assets[str(WIDTHS[-1])][0])['sha256'][:14]
        paths, payloads = {}, {}
        for size, (terrain, masks) in assets.items():
            tile_path = f'terrain/fjords/v6/{token}/coast-{size}.tif'
            mask_path = f'restart/fjords/v6/{token}/ownership-{size}.npz'
            paths[size] = dict(terrain=tile_path, ownership=mask_path)
            payloads[tile_path] = (terrain, file_identity(terrain))
            payloads[mask_path] = (masks, file_identity(masks))
        report.update(files=paths, receipt=f'restart/fjords/v6/{token}/construction.json')
        journal = folder / 'construction.json'
        save(journal, report)
        payloads[report['receipt']] = (journal, file_identity(journal))
        result = publish(STORE, token, payloads, dict(registry=registry, branch=report['branch'],
            construction=report['receipt']), load_json(POLICY), folder)
        save(args.out / 'COAST.json', dict(**report, release=result['manifest']))


if __name__ == '__main__':
    dispatch(main)
