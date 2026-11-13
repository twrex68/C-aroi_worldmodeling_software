"""Independent saved-response/source readback and coverage-only measurements."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from affine import Affine
from pyproj import CRS, Transformer

ap = argparse.ArgumentParser()
for k in ('root', 'work', 'out'):
    ap.add_argument('--' + k, type=Path, required=True)
a = ap.parse_args()
a.work.mkdir()
a.out.mkdir()
D = a.root / 'ChatGPT/world_model/evidence/sq13'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
report = dict(passed=False, retained_responses=0, failed_responses=[], source_grids=[],
    admitted_area_km2=0, qualified_examples=0, qualified_banks=0, new_layouts=0, terrain_attempts=0)
for job in ('metadata_r1', 'screen_r1', 'followup_r1'):
    owner = read(D / (job + '_owner.result.json'))
    assert owner['exit_code'] == 0 and owner['accounting']['active_processes'] == 0
    result = read(D / job / 'out/REPORT.json')
    for response in result['responses']:
        if response['status'] in ('RETAINED', 'METADATA_RETAINED'):
            p = a.root / response['path']
            assert sha(p) == response['sha256'] and p.stat().st_size == response['bytes']
            report['retained_responses'] += 1
        elif response['status'] == 'FAILED':
            report['failed_responses'].append(dict(job=job, id=response['id'], failure=response['failure']))
meta = read(D / 'metadata_r1/out/REPORT.json')
prior = read(a.root / 'ChatGPT/world_model/evidence/nq13/retained_r1/out/RETAINED_QUALIFICATION.json')
for source in meta['sources']:
    assert sha(a.root / source['readback']) == source['readback_sha256']
    row = next(r for r in prior['rows'] if r['id'] == source['id'])
    assert sha(a.root / row['grid']) == row['grid_sha256']
    report['source_grids'].append(dict(id=source['id'], path=row['grid'], sha256=row['grid_sha256'], unchanged=True))
ids = set(read(D / 'metadata_r1/out/flat_tops_image_ids.json')['objectIds'])
catalogue = read(D / 'screen_r1/out/flat_tops_catalogue_0.json')
features = catalogue['features']
retained = {f['attributes']['OBJECTID'] for f in features}
assert not catalogue.get('exceededTransferLimit') and len(retained) == 40 and retained < ids
dates = sorted({f['attributes']['acquisition_date'] for f in features})
followup = read(D / 'followup_r1/out/REPORT.json')
im = followup.get('flat_tops_image')
if im:
    assert set(im['object_ids']) == retained
    with rasterio.open(a.root / im['path']) as ds:
        assert (ds.width, ds.height, ds.count) == (2048, 2048, 4)
        rgba = ds.read()
        alpha = rgba[3]
        opaque = alpha == 255
        report['flat_tops_imagery'] = dict(width=ds.width, height=ds.height,
            opaque_pixels=int(opaque.sum()), nonzero_alpha_pixels=int((alpha>0).sum()), total_pixels=alpha.size,
            opaque_fraction=float(opaque.mean()), nonblack_rgb_pixels=int(np.any(rgba[:3] != 0,axis=0).sum()),
            catalogue_records_retained=len(retained), catalogue_ids_observed=len(ids),
            acquisition_dates_utc=[datetime.fromtimestamp(d/1000,timezone.utc).isoformat() for d in dates],
            nominal_source_resolution_m=sorted({f['attributes']['resolution_value'] for f in features}),
            missing_pixels_are_unobserved=True, overall_coverage_complete=False,
            pixel_fraction_is_not_landscape_area=True, no_cloud_or_landcover_mask_inferred=True)
collection = read(D / 'metadata_r1/out/canterbury_2024_collection.json')
capture_file = D / 'screen_r1/out/canterbury_2024_capture/response.bin'
assert '1220' + sha(capture_file) == collection['assets']['capture_area']['file:checksum']
capture = read(capture_file)
row = next(r for r in prior['rows'] if r['id'] == 'canterbury_foothills')
with rasterio.open(a.root / row['grid']) as ds:
    z = ds.read(1)
    valid = (ds.read_masks(1)>0) & np.isfinite(z) & ~np.isin(z, [-9999,-32768,-32767])
    # Independent four-slice intersection, not the producer's reshape/reduce.
    complete = valid[::2,::2] & valid[1::2,::2] & valid[::2,1::2] & valid[1::2,1::2]
    target = CRS.from_proj4('+proj=aeqd +lat_0=-43.55 +lon_0=171.65 +datum=WGS84 +units=m')
    tx = Transformer.from_crs(ds.crs, target, always_xy=True)
    rr, cc = np.indices(complete.shape, dtype=float)
    inside = np.ones(complete.shape, dtype=bool)
    for dr,dc in ((0,0),(0,1),(1,0),(1,1)):
        x,y = tx.transform(ds.transform.c+(cc+dc)*50, ds.transform.f-(rr+dr)*50)
        inside &= (abs(x)<=24999)&(abs(y)<=24999)
    support = complete & inside
    assert int(support.sum()) == row['candidates'][0]['complete_registered_50m_cells_inside_study']
    geom = transform_geom('EPSG:4326', ds.crs, capture['geometry'])
    transform = ds.transform * Affine.scale(2)
    covered = rasterize([(geom,1)], out_shape=support.shape, transform=transform, dtype='uint8').astype(bool)
    polygons = geom['coordinates'] if geom['type']=='MultiPolygon' else [geom['coordinates']]
    lines = [(dict(type='LineString', coordinates=ring),1) for polygon in polygons for ring in polygon]
    boundary = rasterize(lines, out_shape=support.shape, transform=transform, all_touched=True, dtype='uint8').astype(bool)
    interior = support & covered & ~boundary
    np.savez_compressed(a.out/'canterbury_capture_screen.npz', numeric_study=support,
        simplified_capture_interior=interior, capture_boundary=boundary&support)
    report['canterbury_imagery_capture'] = dict(
        registered_numeric_study_cells=int(support.sum()),
        simplified_capture_interior_cells=int(interior.sum()),
        simplified_capture_boundary_cells=int((boundary&support).sum()),
        projected_interior_km2=float(interior.sum())*.0025,
        projected_numeric_study_km2=float(support.sum())*.0025,
        coverage_fraction=float(interior.sum()/support.sum()),
        source_crs=ds.crs.to_string(), transform=list(transform)[:6],
        source_capture_sha256=sha(capture_file), imagery_pixels_downloaded=0,
        capture_polygon_is_simplified=True, exact_pixel_coverage_verified=False,
        eligible_area=False, temporal_interval=collection['extent']['temporal']['interval'],
        licence=collection['license'], metadata_is_not_visual_screening=True)
report.update(passed=True, interpretation='Readback and numeric coverage checks only; sources remain unqualified.',
    source_use_manifest_unchanged=True, full_lp_plate_held=True)
(a.out/'VERIFY.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
