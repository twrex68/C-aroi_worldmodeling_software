"""Read-only source coverage qualification; no source admission or terrain."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import rasterio
from pyproj import CRS, Transformer

ap = argparse.ArgumentParser()
for key in ('root', 'work', 'out'):
    ap.add_argument('--' + key, type=Path, required=True)
a = ap.parse_args()
a.work.mkdir()
a.out.mkdir()
R = a.root
D = R / 'ChatGPT/world_model/evidence/ncr13'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(name, value):
    (a.out / name).write_text(json.dumps(value, indent=2), encoding='utf-8')


catalogues = [read(p) for p in sorted((D / 'catalogue_r1/out/catalogue').glob('*/LONG_LIST.json'))]
by_source = {}
for catalogue in catalogues:
    for candidate in catalogue['candidates']:
        if candidate.get('retained_id'):
            by_source.setdefault(candidate['retained_id'], []).append(candidate)
screen = read(D / 'screen_r1/out/SCREENED_GRIDS.json')
rows = []
for item in screen['items']:
    ident = item['retained_id']
    p = R / item['grid']
    assert sha(p) == item['grid_sha256']
    meta = read(R / item['readback_path'])
    assert sha(R / item['readback_path']) == item['readback_sha256']
    with rasterio.open(p) as ds:
        z = ds.read(1)
        valid = (ds.read_masks(1) != 0) & np.isfinite(z)
        literal_sentinels = np.isin(z, [-9999, -32768, -32767]) & valid
        valid &= ~literal_sentinels
        h, w = z.shape
        assert h % 2 == w % 2 == 0 and ds.res == (25, 25)
        complete = valid.reshape(h // 2, 2, w // 2, 2).all(axis=(1, 3))
        candidates = []
        for candidate in by_source[ident]:
            lat, lon = candidate['centre_latlon']
            target = CRS.from_proj4(f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m')
            tx = Transformer.from_crs(ds.crs, target, always_xy=True)
            rr, cc = np.indices(complete.shape, dtype=np.float64)
            inside = np.ones(complete.shape, dtype=bool)
            for dr, dc in ((0, 0), (0, 1), (1, 0), (1, 1)):
                x = ds.transform.c + (cc + dc) * 50
                y = ds.transform.f - (rr + dr) * 50
                xx, yy = tx.transform(x, y)
                # One-metre inward margin makes transformed-corner curvature
                # irrelevant at this coarse coverage-screen precision.
                inside &= (np.abs(xx) <= 24999) & (np.abs(yy) <= 24999)
            count = int((complete & inside).sum())
            candidates.append(dict(bank_id=candidate['bank_id'], status=candidate['proposed_status'],
                complete_registered_50m_cells_inside_study=count,
                projected_numeric_support_km2=count * 0.0025,
                area_is_eligible=False, role_core_not_delineated=True))
        row = dict(id=ident, grid=item['grid'], grid_sha256=item['grid_sha256'],
            readback=item['readback_path'], original_provider=meta.get('actual_provider', meta.get('provider')),
            source_crs=ds.crs.to_string(), raw_spacing_m=25,
            numeric_cells=int(valid.sum()), total_cells=valid.size, numeric_fraction=float(valid.mean()),
            exact_zeros_not_classified=int((valid & (z == 0)).sum()),
            unmasked_literal_sentinels=int(literal_sentinels.sum()),
            complete_registered_50m_cells=int(complete.sum()), candidates=candidates,
            eligible_area_km2=None, qualified=False)
        if ident == 'napf_upland':
            cp = R / 'ChatGPT/world_model/evidence/LP_R04_20261025/district_swiss_metadata_20261110/out/napf_upland.CATALOGUE.json'
            cat = read(cp)
            all_tiles = set()
            for page in cat['pages']:
                pp = R / page['path']
                assert sha(pp) == page['sha256']
                for feature in read(pp)['features']:
                    if any(key.endswith('_2_2056_5728.tif') for key in feature['assets']):
                        x, y = map(int, feature['id'].rsplit('_', 1)[1].split('-'))
                        all_tiles.add(x * 10000 + y)
            attempted = set()
            for source in meta['source_files']:
                assert not source.get('failure')
                x, y = map(int, source['stac_id'].rsplit('_', 1)[1].split('-'))
                attempted.add(x * 10000 + y)
            assert len(all_tiles) == cat['unique_latest_2m_tiles']
            tx = Transformer.from_crs(ds.crs, 2056, always_xy=True)
            rr, cc = np.indices(z.shape, dtype=np.float64)
            x, y = tx.transform(ds.transform.c + (cc + .5) * 25, ds.transform.f - (rr + .5) * 25)
            codes = np.floor(x / 1000).astype(np.int64) * 10000 + np.floor(y / 1000).astype(np.int64)
            catalogued = np.isin(codes, list(all_tiles))
            requested = np.isin(codes, list(attempted))
            row['gap_diagnosis'] = dict(catalogue_tiles=len(all_tiles), successful_tile_reads=len(attempted),
                unattempted_in_selected_batch=len(meta['unattempted_source_files']),
                not_in_selected_batch=len(all_tiles) - len(attempted) - len(meta['unattempted_source_files']),
                catalogued_cell_centres=int(catalogued.sum()),
                missing_cell_centres_in_unattempted_tiles=int((~valid & catalogued & ~requested).sum()),
                missing_centres_in_attempted_tiles=int((~valid & requested).sum()),
                numeric_centres_outside_attempted_tiles=int((valid & ~requested).sum()),
                cause='Incomplete bounded acquisition, not a project canopy/occlusion exclusion mask.',
                uncertainty='Tile-edge resampling can cross a centre tile boundary. Catalogue presence does not prove every unrequested height.')
        if ident == 'maniototo':
            rr, cc = np.indices(z.shape, dtype=np.float64)
            tx = Transformer.from_crs(ds.crs, 2193, always_xy=True)
            x, y = tx.transform(ds.transform.c + (cc + .5) * 25, ds.transform.f - (rr + .5) * 25)
            within = np.zeros(z.shape, dtype=bool)
            for source in meta['source_files']:
                assert not source.get('failure')
                t = source['native_transform']
                sh = source['native_shape']
                within |= (x >= t[2]) & (x < t[2] + sh[1]) & (y <= t[5]) & (y > t[5] - sh[0])
            row['gap_diagnosis'] = dict(successful_tile_reads=len(meta['source_files']),
                requested_tile_rectangle_cell_centres=int(within.sum()),
                cells_outside_requested_tile_rectangles=int((~within).sum()),
                missing_inside_requested_tiles=int((~valid & within).sum()),
                cause='Provider numeric coverage gap within successfully read tile rectangles; consistent with the dated regional lidar survey report.',
                exclusions_applied_by_acquirer=False,
                scope='Retained 39 km context; not a claim that all providers or current products lack coverage.',
                d06_disposition='Remains rejected for a compressional mechanism, independently of data availability.')
        rows.append(row)
        save('RETAINED_QUALIFICATION.json', dict(complete=False, rows=rows, new_admissions=0))
save('RETAINED_QUALIFICATION.json', dict(complete=True, rows=rows, new_admissions=0,
    numeric_support_is_not_eligible_area=True, qualification_scope='Complete 50 m support and data-gap lineage only',
    original_heights_and_masks_unchanged=True, new_layouts=0, terrain_attempts=0))
banks = []
for cat in catalogues:
    preferred = [x for x in cat['candidates'] if x['proposed_status'] == 'preferred']
    bank = dict(bank_id=cat['bank_id'], roster_approved=True, preferred_count=len(preferred),
                qualified_count=0, qualified_area_km2=0, candidates=[])
    for c in preferred:
        support = next((v for r in rows if r['id'] == c.get('retained_id') for v in r['candidates'] if v['bank_id'] == cat['bank_id']), None)
        bank['candidates'].append(dict(id=c['candidate_id'], continent=c['continent'], retained_numeric_support=support,
            next_gate='Resolve lineage and role, then dated imagery/exclusions and complete-support measures' if support else 'Verify exact class footprint and pin bounded numeric provider asset',
            qualified=False))
    banks.append(bank)
save('BANK_QUALIFICATION_STATE.json', dict(banks=banks, approval='../APPROVAL.json',
    source_area_does_not_limit_generated_area=True, T6_invoked=False,
    full_LP_plate_held_until_banks_qualify=True))
