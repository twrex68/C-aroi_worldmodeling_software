"""Test the southeast coastal continuation of LP-F2 branch o893 on two wider charts."""
import math
import os
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import rasterio
from scipy import ndimage as nd

from diagnose import APPROVED, HERE, KEY, MASTER, NO, SIZE, STORE, FineGeography, declared, dispatch, inverse
from diagnose import constrain, load_json, previous, save, shelf, signed_profiles, tile, verify_production_inputs
from build import HALO
from cearoi_native_geom_v1 import NativeTransform
from sites import FRAME
from world_model.evidence.fa33.check import routes as signed_routes

BOX = [798, 1465, 861, 1601]
WIDTHS = (640, 800)
CORE = np.s_[:SIZE, :SIZE]
CONTACT = np.s_[280:352, 280:352]


def cell_class(data):
    return (data[0] != NO).astype(np.uint8) + (data[1] != NO)


def fit(width, geo, master, accepted, site, profiles, tf):
    result, reason = tile(geo, master, accepted, KEY, regional=True, rows=width, cols=width)
    if result is None:
        return dict(status='HOLD', width=width, reason=reason), None
    data, aff, metrics, masks = result
    dims = (width, width)
    land, detail = geo.d110.window(aff, dims)
    prior = previous(master, aff, dims)
    shelf_data = shelf(STORE, aff, dims, master.crs)
    shelf_cells = shelf_data[0] != NO
    prior[:, shelf_cells] = shelf_data[:, shelf_cells]
    reviewed = previous(accepted, aff, dims)
    constrain(data, prior, reviewed, land & ~detail, metrics, masks)
    state = cell_class(data)
    assert np.all(data[1, state == 2] == 0.) and np.all(data[0, state == 2] < 0.)
    assert np.all(data[0, state == 1] > 0.)
    np.testing.assert_array_equal(data[:, masks['fixed']], prior[:, masks['fixed']])
    ref = reviewed[0] != NO
    np.testing.assert_array_equal(data[:, ref], reviewed[:, ref])
    labels, _ = nd.label(state == 2)
    supported = np.unique(labels[(prior[1] == 0.) | (reviewed[1] == 0.)])
    supported = supported[supported != 0]
    wet_with_prior = np.isin(labels, supported)
    bounds = SimpleNamespace(transform=aff)
    controlled = signed_routes(site, bounds, data[:, :SIZE, :SIZE], prior[:, :SIZE, :SIZE], profiles, tf)
    missing = land & detail & (state == 0)
    new_land_wet = land & detail & (state == 2) & (prior[1] == NO) & (reviewed[1] == NO)
    coastal = state[CONTACT]
    coastal_landed = land[CONTACT]
    probed = [int(state[313, 317]), *map(float, data[:, 313, 317])]
    proof = dict(status='READ', width=width, full_missing_detailed_dry_mask=int(missing.sum()),
        core_missing_detailed_dry_mask=int(missing[CORE].sum()), contact_class_counts=np.bincount(coastal.ravel(), minlength=3).tolist(),
        contact_native_land_state_counts=np.bincount(coastal[coastal_landed], minlength=3).tolist(),
        unsupported_contact_wet=int(((coastal == 2) & ~wet_with_prior[CONTACT]).sum()),
        native_land_new_wet_without_signed_connection=int((new_land_wet & ~wet_with_prior)[CORE].sum()),
        fixed_predecessor_cells=int(masks['fixed'].sum()), fixed_reference_cells=int(ref.sum()),
        fixed_shelf_cells=int(shelf_cells.sum()), source_routes=controlled, original_hole_class_bed_stage=probed)
    return proof, (state, data[0], land, detail)


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', BOX, root=root)
    tf = NativeTransform.from_json(root / FRAME)
    width = max(WIDTHS)
    rr = KEY[0]*SIZE + np.arange(-HALO, width+HALO) + .5
    cc = KEY[1]*SIZE + np.arange(-HALO, width+HALO) + .5
    lat, lon = inverse(rr[:, None]+np.zeros((1, cc.size)), cc[None, :]+np.zeros((rr.size, 1)))
    origin = np.array(tf.latlon(0, 0))
    step = np.array(tf.latlon(1, 1)) - origin
    ys, xs = (lat-origin[0])/step[0], (lon-origin[1])/step[1]
    actual = [math.floor(ys.min())-12, math.floor(xs.min())-12,
        math.floor(ys.max())+14, math.floor(xs.max())+14]
    declared.require_inside('lp', actual, root=root)
    plan = load_json(HERE.parent / 'fa33/sites_r2/out/SITES.json')
    verify_production_inputs(plan)
    site = next(item for item in plan['queue'] if tuple(item['tile']) == KEY)
    profiles = signed_profiles()
    geo = FineGeography(root, profiles)
    proof = dict(registry=declared.record()['registry_sha256'], site=site['branch'], source_tile=list(KEY),
        native_read_bounds=actual, class_order=['unsupported', 'dry_ground', 'mean_sea_water'], fits=[])
    fields = []
    with rasterio.open(STORE / MASTER) as master, rasterio.open(load_json(APPROVED)['terrain']) as accepted:
        for size in WIDTHS:
            evidence, arrays = fit(size, geo, master, accepted, site, profiles, tf)
            proof['fits'].append(evidence)
            fields.append(arrays)
    if all(item is not None for item in fields):
        a, b = fields
        same = a[0][CONTACT] == b[0][CONTACT]
        both_dry = (a[0][CONTACT] == 1) & (b[0][CONTACT] == 1)
        difference = (a[1][CONTACT] - b[1][CONTACT])[both_dry]
        proof['contact_comparison'] = dict(cells=int(same.size), matching_classes=int(same.sum()),
            dry_RMSE_m=float(np.sqrt(np.mean(difference**2))) if difference.size else None,
            disputed_native_dry_mask_cells=int((~same & a[2][CONTACT] & a[3][CONTACT]).sum()))
        proof['status'] = 'REVIEW' if same.all() and all(
            fit['core_missing_detailed_dry_mask'] == fit['native_land_new_wet_without_signed_connection'] == 0
            for fit in proof['fits']) else 'HOLD'
    else:
        proof['status'] = 'HOLD'
    save(args.out / 'PAIRED.json', proof)


if __name__ == '__main__':
    dispatch(main)
