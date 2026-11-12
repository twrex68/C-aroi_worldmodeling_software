"""Compare saved WCS samples with retained 5 m source deliveries and coverage.

REUSE CHECK: national_source_readback_20261031_r4 supplies the original raw
members. Read them in memory; no copy, mosaic, new plate or source admission.
"""
from pathlib import Path
import argparse
import hashlib
import json
import zipfile
import numpy as np
import rasterio
from rasterio.io import MemoryFile
from rasterio.warp import reproject, Resampling

R = Path(__file__).resolve().parents[4]
B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap = argparse.ArgumentParser(); ap.add_argument('--out', type=Path, required=True)
out = ap.parse_args().out; out.mkdir()
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
registration = read(B/'spain_registration_20261111/out/REPORT.json')
native = read(B/'national_source_readback_20261031_r4/READBACK.json')
screen = read(B/'qualification_screen_20261110/out/READBACK.json')
approval = read(B/'qualification_confirmation_20261110/APPROVAL.json')
results = []
for name in ['campina_cordoba', 'campina_guadalete']:
    view = next(v for v in native['views'] if v['key'] == name+'_0.075')
    source = view['source']; archive = Path(source['path'])
    assert sha(archive) == source['sha256']
    fresh = next(r for r in registration['results'] if r['id'] == name+'_5')
    p = R/fresh['path']; assert sha(p) == fresh['sha256']
    with rasterio.open(p) as ds:
        new = ds.read(1).astype(float); t, crs, bounds = ds.transform, ds.crs, ds.bounds
    delta, witnesses = [], []
    with zipfile.ZipFile(archive) as zf:
        for item in source['members']:
            raw = zf.read(item['member'])
            assert hashlib.sha256(raw).hexdigest() == item['sha256']
            with MemoryFile(raw) as mem, mem.open() as ds:
                # EPSG:3042 and EPSG:25830 have identical easting/northing geometry;
                # rasterio uses traditional x/y for both, despite EPSG axis labels.
                assert ds.crs.to_epsg() in (3042, 25830)
                b = ds.bounds
                if b.right <= bounds.left or b.left >= bounds.right or b.top <= bounds.bottom or b.bottom >= bounds.top:
                    continue
                old = ds.read(1).astype(float); avg = np.full(new.shape, np.nan)
                reproject(old, avg, src_transform=ds.transform, src_crs=ds.crs, src_nodata=ds.nodata,
                          dst_transform=t, dst_crs=crs, dst_nodata=np.nan, resampling=Resampling.bilinear)
                from scipy.ndimage import binary_erosion
                good = binary_erosion(np.isfinite(avg), iterations=2)
                delta.extend((new[good]-avg[good]).tolist())
                witnesses.append(dict(member=item['member'], sha256=item['sha256'], dtype=ds.dtypes[0],
                    spacing=list(ds.res), transform=list(ds.transform), nodata=ds.nodata, compared_cells=int(good.sum())))
    d = np.asarray(delta); assert d.size
    ref = next(r for r in screen['references'] if r['id'] == name)
    grid = Path(ref['grid']); assert sha(grid) == ref['grid_sha256']
    with np.load(grid) as f:
        h = f['height_m']; assert np.isfinite(h).all()
    total = h.size/1600; accepted = approval['source_areas_km2'][name]
    results.append(dict(id=name, original_archive_sha256=source['sha256'], members_verified=len(source['members']),
        witnesses=witnesses, compared_cells=int(d.size), median_difference_m=float(np.median(d)),
        p95_absolute_difference_m=float(np.percentile(abs(d),95)), maximum_absolute_difference_m=float(max(abs(d))),
        comparison_note='Old delivered values bilinearly evaluated on new 5 m grid; overlapping members may contribute duplicate witnesses. Consistency only, not absolute accuracy.',
        retained_grid_shape=list(h.shape), retained_grid_sha256=ref['grid_sha256'], retained_numeric_area_km2=total,
        already_admitted_km2=accepted, maximum_remaining_raw_area_km2=total-accepted))
report = dict(results=results, raw_additional_capacity_km2=sum(r['maximum_remaining_raw_area_km2'] for r in results),
    shortfall_if_every_retained_cell_were_admissible_km2=519.203125-sum(r['maximum_remaining_raw_area_km2'] for r in results),
    newly_admitted_area_km2=0, layouts=0, notes='Upper bound only; imagery, masks, overlaps and release/datum qualification remain. Original arrays are unchanged.')
(out/'REPORT.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
print(json.dumps({k:report[k] for k in ('raw_additional_capacity_km2','shortfall_if_every_retained_cell_were_admissible_km2')}))
