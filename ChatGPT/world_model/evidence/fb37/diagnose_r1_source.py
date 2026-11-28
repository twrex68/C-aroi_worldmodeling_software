"""Locate the one missing detailed-district cell on the LP-F2 o893 branch."""
import os
from pathlib import Path
import sys

import numpy as np
import rasterio

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'fa33'))
from batches import verified_installation
from build import APPROVED, MASTER, NO, SIZE, STORE, previous, tile
from chart import inverse
from faces import DIRECTIONS, fit_faces
from fine import FineGeography, constrain
from regional_support import shelf
from sites import dispatch, load_json, save, signed_profiles, verify_production_inputs
from world_model.obligations import declared

KEY = (-48, -112)


def local_holes(data, land, district):
    return {tuple(map(int, rc)) for rc in np.argwhere(land & district & (data[0] == NO))}


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=root)
    declared.require_inside('lp', [799, 1459, 857, 1548], root=root)
    registry = declared.record()['registry_sha256']
    current, queue = verified_installation(STORE, registry)
    site = next(item for item in queue['deferred'] if tuple(item['tile']) == KEY)
    assert site['branch'] == 'LP_branch_o893' and site['cells'] == 1
    plan = load_json(HERE.parent / 'fa33/sites_r2/out/SITES.json')
    verify_production_inputs(plan)
    profiles = signed_profiles()
    geo = FineGeography(root, profiles)
    nearby = {tile_key: v for v in queue['completed'] if (tile_key := tuple(v['tile'])) in
        {(KEY[0]+dy, KEY[1]+dx) for _, dy, dx in DIRECTIONS}}
    with rasterio.open(STORE / MASTER) as master, rasterio.open(load_json(APPROVED)['terrain']) as approved:
        base, reason = tile(geo, master, approved, KEY, regional=True)
        assert base is not None, reason
        data, aff, metrics, masks = base
        land, district = geo.d110.window(aff, (SIZE, SIZE))
        before = local_holes(data, land, district)
        raw = data.copy()
        evidence, reason = fit_faces(geo, master, approved, KEY, nearby, data, aff, metrics, masks)
        if evidence is None:
            save(args.out / 'DIAGNOSIS.json', dict(status='HOLD', site=site, registry=registry,
                independently_checked_squares=current['plots'], face_refusal=reason, raw_missing=sorted(before)))
            return
        base_pair = previous(master, aff, (SIZE, SIZE))
        shelf_pair = shelf(STORE, aff, (SIZE, SIZE), master.crs)
        known_shelf = shelf_pair[0] != NO
        base_pair[:, known_shelf] = shelf_pair[:, known_shelf]
        ref = previous(approved, aff, (SIZE, SIZE))
        constrain(data, base_pair, ref, land & ~district, metrics, masks)
        after = local_holes(data, land, district)
        wider, why = tile(geo, master, approved, KEY, regional=True, rows=SIZE+16, cols=SIZE+16)
        assert wider is not None, why
        enlarged = wider[0][:, :SIZE, :SIZE]
        wide_holes = local_holes(enlarged, land, district)
        coordinates = []
        for row, col in sorted(after):
            x, y = aff * (col+.5, row+.5)
            lat, lon = inverse(-y/50., x/50.)
            iy, ix = np.rint((np.array([lat, lon])-geo.origin)/geo.step).astype(int)
            assert bool(land[row, col] and district[row, col] and not known_shelf[row, col])
            coordinates.append(dict(tile_cell=[row, col], xy_m=[x, y], nearest_native_cell=[int(iy), int(ix)],
                native_class=int(geo.cls[iy, ix]), native_lake=int(geo.lake[iy, ix]), prepared=raw[:, row, col].tolist(),
                wide=enlarged[:, row, col].tolist(), historical=base_pair[:, row, col].tolist(),
                approved=ref[:, row, col].tolist(),
                fitted_neighbourhood=data[:, max(0, row-1):row+2, max(0, col-1):col+2].tolist(),
                source_pin=bool(masks['drawn_pins'][row, col]), fixed=bool(masks['fixed'][row, col])))
    save(args.out / 'DIAGNOSIS.json', dict(status='PASS', site=site, registry=registry,
        independently_checked_squares=current['plots'], nearby_squares=[list(key) for key in nearby],
        initially_missing=sorted(before), fitted_missing=sorted(after), wide_missing=sorted(wide_holes),
        disconnected_wet_in_raw_chart=metrics['new_water_deferred_for_shelf_join'], cells=coordinates))


if __name__ == '__main__':
    dispatch(main)
