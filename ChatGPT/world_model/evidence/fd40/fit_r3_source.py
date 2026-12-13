"""Retain the highest-ready verified-template coast fit on two independent chart sizes."""
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace

import numpy as np
import rasterio

from survey import (APPROVED, FRAME, HERE, MASTER, NO, OUTPUT, SIZE, STORE, FineGeography,
    NativeTransform, connections, declared, details, dispatch, file_identity, fit, load_json,
    native_extent, save, signed_profiles, verify_production_inputs)
from build import write
from sites import POLICY
from world_model.evidence.fa33.check import routes
from world_model.lp_production_store import publish

WIDTHS=(512,640)


def check_fit(width, site, geo, master, accepted, profiles, root, gaps):
    key = tuple(site['tile'])
    bounds = native_extent(key, width, geo.tf, root)
    built, why = fit(geo, master, accepted, key, width, OUTPUT)
    if built is None:
        return None, dict(status='HOLD', width=width, native_bounds=bounds, reason=why)
    data, affine, metrics, masks = built
    missing, original, reference, shelf_cells = details(data, affine, geo, master, accepted, metrics, masks)
    known, wet = data[0] != NO, data[1] != NO
    np.testing.assert_array_equal(data[:,masks['fixed'] | shelf_cells],original[:,masks['fixed'] | shelf_cells])
    approved = reference[0] != NO
    np.testing.assert_array_equal(data[:,approved],reference[:,approved])
    pinned = masks['drawn_pins'] & ~approved
    np.testing.assert_array_equal(data[:,pinned],original[:,pinned])
    assert np.all(data[1,wet] == 0.) and np.all(data[0,wet] < 0.)
    assert np.all(data[0,known & ~wet] > 0.)
    connected, open_sea = connections(wet, original[1] == 0., masks['native_marine_seed'])
    yy,xx = gaps.T
    new_sea = wet & masks['new_coastal_water']
    marked = routes(site, SimpleNamespace(transform=affine), data[:,:SIZE,:SIZE], original[:,:SIZE,:SIZE], profiles, geo.tf)
    proof = dict(width=width, chart_km=width*.05, native_bounds=bounds, supported=int(known.sum()),
        fixed=int(masks['fixed'].sum()), exact_R13_shelf=int(shelf_cells.sum()),
        fixed_R13_shelf_halo=metrics['retained_shelf_halo_cells'],
        exact_drawn=int(pinned.sum()), exact_F3=int(approved.sum()), missing_detail=int(missing.sum()),
        physical_face=int(new_sea.sum()), face_to_open_sea=int((new_sea & open_sea).sum()),
        unsupported_wet=int((wet & ~connected).sum()), source_routes=marked,
        former_gap_to_open_sea=int(open_sea[yy,xx].sum()),
        former_gap_beds_m=data[0,yy,xx].tolist(), former_gap_stages_m=data[1,yy,xx].tolist())
    passed = (not missing.any() and not np.any(wet & ~connected) and np.all(open_sea[yy,xx]) and
        new_sea.any() and np.all(open_sea[new_sea]))
    proof['status'] = 'PASS' if passed else 'HOLD'
    land, district = geo.d110.window(affine,data.shape[1:])
    masks['registered_detailed_land'] = land & district
    masks['approved_F3'] = approved
    return (data, affine, masks), proof


def retain(args, records, tests, rasters, crs, registry, survey_path):
    site, coords = records
    a,b = rasters
    a_known, b_known = a[0][0] != NO, b[0][0] != NO
    valid = a_known & b_known
    support = a_known ^ b_known
    changing_stage = valid & (a[0][1] != b[0][1])
    changed = support | changing_stage
    controlled = a[2]['fixed'] | b[2]['fixed'] | a[2]['shelf'] | b[2]['shelf'] | a[2]['approved_F3'] | b[2]['approved_F3']
    assert not np.any(changed & controlled)
    detailed = a[2]['registered_detailed_land']
    np.testing.assert_array_equal(detailed,b[2]['registered_detailed_land'])
    assert not np.any(support & detailed)
    diff = abs(a[0][0,valid] - b[0][0,valid])
    compare = dict(common_numeric_cells=int(valid.sum()), same_support=not support.any(), same_wet_mask_on_common=not changing_stage.any(),
        support_difference=int(support.sum()), common_stage_difference=int(changing_stage.sum()),
        varying_stage_in_registered_detailed_land=int((changing_stage & detailed).sum()), differences_on_fixed=0,
        differing_positions=np.argwhere(changed)[:64].tolist(),
        maximum_height_difference_m=float(diff.max()), RMSE_m=float(np.sqrt(np.mean(diff**2))))
    with tempfile.TemporaryDirectory(dir=args.work) as tmp:
        temp = Path(tmp)
        paths, files = {}, {}
        for width,(data,affine,masks) in zip(WIDTHS,rasters,strict=True):
            tif = temp/f'coast-{width}.tif'
            write(tif,data,crs,affine)
            with rasterio.open(tif) as reopened:
                np.testing.assert_array_equal(reopened.read(),data)
            ownership = temp/f'ownership-{width}.npz'
            np.savez_compressed(ownership,**masks)
            paths[str(width)] = (tif,ownership)
        suffix = site['branch'].split('_')[-1]
        key = f'fd40-{suffix}-'+file_identity(paths[str(WIDTHS[-1])][0])['sha256'][:14]
        names = {}
        for width,(tif,msk) in paths.items():
            terrain = f'terrain/fjords/v6/{key}/coast-{width}.tif'
            controls = f'restart/fjords/v6/{key}/ownership-{width}.npz'
            names[width] = dict(terrain=terrain,ownership=controls)
            for name,path in ((terrain,tif),(controls,msk)):
                files[name] = (path,file_identity(path))
        receipt = f'restart/fjords/v6/{key}/construction.json'
        result = dict(status='PASS', registry=registry, branch=site['branch'], source_tile=site['tile'],
            native_bounds=tests[-1]['native_bounds'], output_shape=[OUTPUT,OUTPUT], survey_identity=file_identity(survey_path),
            cells_missing_in_expanded_predecessor=coords.tolist(), fits=tests, comparison=compare, files=names, receipt=receipt,
            workers={str(p.name):file_identity(p) for p in (Path(__file__),HERE/'survey.py',HERE.parent/'fo38/coast_form.py')})
        journal = temp/'construction.json'
        save(journal,result)
        files[receipt] = (journal,file_identity(journal))
        release = publish(STORE,key,files,dict(registry=registry,construction=receipt,branch=site['branch']),
            load_json(POLICY),temp)
        return dict(**result, release=release['manifest'])


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[773,2848,825,2956],root=root)
    registry = declared.record()['registry_sha256']
    surveys = ((p,load_json(p)) for p in sorted(HERE.glob('survey_r*/out/SURVEY.json'),reverse=True))
    survey_path,screening = next((p,s) for p,s in surveys if s['status'] == 'PASS')
    assert screening['status'] == 'PASS' and screening['registry'] == registry
    ranked = screening['selection'][:1]
    plan = load_json(HERE.parent/'fa33/sites_r2/out/SITES.json')
    verify_production_inputs(plan)
    sites = {tuple(site['tile']):site for site in plan['queue']}
    profiles = signed_profiles()
    geo = FineGeography(root,profiles)
    out = args.out/'BUILT.json'
    tested = []
    with rasterio.open(STORE/MASTER) as master, rasterio.open(load_json(APPROVED)['terrain']) as approved:
        for name in ranked:
            screen = next(r for r in screening['sites'] if r['branch'] == name)
            coords = np.array(screen['former_gap_cells'], dtype=int).reshape(-1,2)
            if not len(coords):
                continue
            site = sites[tuple(screen['tile'])]
            tests, rasters = [], []
            for size in WIDTHS:
                raster, proof = check_fit(size,site,geo,master,approved,profiles,root,coords)
                tests.append(proof)
                rasters.append(raster)
                if proof['status'] != 'PASS':
                    break
            tested.append(dict(branch=name, trials=tests))
            if len(tests) == len(WIDTHS) and all(test['status'] == 'PASS' for test in tests):
                completed = retain(args,(site,coords),tests,rasters,master.crs,registry,survey_path)
                if completed:
                    save(out,dict(**completed,prior_trials=tested[:-1]))
                    return
            save(out,dict(status='HOLD',prior_trials=tested))
    save(out,dict(status='HOLD',prior_trials=tested,ready_screened=ranked))


if __name__ == '__main__':
    dispatch(main)
