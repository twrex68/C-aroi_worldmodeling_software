"""Separate saved-mask checks using dilation and raw-image centre projections.

This checks custody, exclusion implementation and registration. It does not
independently certify source absolute accuracy or the scientific thresholds.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import numpy as np
import rasterio
from PIL import Image
from pyproj import Transformer
from scipy.ndimage import binary_dilation, binary_erosion, label

R = Path(__file__).resolve().parents[4]
B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
ap = argparse.ArgumentParser()
ap.add_argument('--out', type=Path, required=True)
a = ap.parse_args()
a.out.mkdir()
sys.stdout = (a.out/'stdout.txt').open('x', buffering=1)
sys.stderr = (a.out/'stderr.txt').open('x', buffering=1)
folder = B/'uruguay_final_mask_r2_20261111/out'
report = read(folder/'REPORT.json')
assert sha(folder/'proposal_masks.npz') == report['masks_sha256']
with np.load(folder/'proposal_masks.npz') as f:
    m = {k: f[k] for k in f.files}
inv = read(B/'uruguay_final_inventory_20261111/out/INVENTORY.json')
source = inv['source_record']
assert sha(R/source['grid']) == source['grid_sha256']
with rasterio.open(R/source['grid']) as ds:
    t, crs, valid = ds.transform, ds.crs, ds.read_masks(1) != 0
assert list(t) == report['transform'] and crs.to_string() == report['crs']
assert np.all(valid[m['proposed_addition']])
prior_path = B/'district_priority_masks_20261111/out/review_masks.npz'
assert sha(prior_path) == '69c86542cae032ceb2a73ab720a5cd17b6f1817f5b53d33dc35e9b18a5b3bb8a'
with np.load(prior_path) as f:
    assert np.array_equal(m['original_candidate'], f['uruguay_lomadas_expanded_candidate'])
    assert np.array_equal(m['prior_anchor'], f['uruguay_lomadas_expanded_prior_anchor'])

def dilate(x, radius):
    yy, xx = np.ogrid[-radius:radius+1, -radius:radius+1]
    return binary_dilation(x, structure=xx*xx+yy*yy <= radius*radius)

cuts = [
    ('2015_other_cover_150m_or_unmapped', ~m['lc2015_good'] | dilate(m['lc2015_other'], 6)),
    ('ponds_canals_civil_works_100m', dilate(m['mapped_hydro_works'], 4)),
    ('mapped_roads_100m', dilate(m['mapped_roads'], 4)),
    ('urban_250m', dilate(m['mapped_urban'], 10)),
    ('coherent_dark_1000m2_75m', dilate(m['image_dark'], 3)),
    ('fine_bright_75m', dilate(m['image_bright'], 3)),
    ('manual_concern_100m', dilate(m['image_manual'], 4)),
]
yy, xx = np.ogrid[-4:5, -4:5]
cuts.append(('imagery_boundary_100m', ~binary_erosion(m['image_coverage'],
             structure=xx*xx+yy*yy <= 16, border_value=0)))
expected = m['original_candidate'].copy()
for name, cut in cuts:
    assert np.array_equal(cut, m[name]), name
    removed = int(np.count_nonzero(expected & cut))/1600
    assert removed == report['removed_sequential_km2'][name], (name, removed)
    expected &= ~cut
assert np.array_equal(expected, m['proposed_addition'])
assert not (expected & m['prior_anchor']).any()
assert int(expected.sum())/1600 == report['proposed_addition_km2']
assert abs(sum(report['removed_sequential_km2'].values())+report['proposed_addition_km2']-578.805625) < 1e-9

# All raw flagged source-pixel centres must land in an exclusion. This uses
# pyproj arithmetic, not the producer's rasterio warp or source-frame transform.
manifest = read(B/'uruguay_final_imagery_r2_20261111/out/MANIFEST.json')
project = Transformer.from_crs(4326, crs, always_xy=True)
checked = []
for row in manifest['assets']:
    assert 'path' in row and sha(R/row['path']) == row['sha256']
    with Image.open(R/row['path']) as im:
        rgba = np.asarray(im.convert('RGBA'))
    maximum = rgba[:, :, :3].max(axis=2)
    groups, _ = label(maximum < 55, np.ones((3, 3), bool))
    sizes = np.bincount(groups.ravel())
    selected = sizes >= 40
    selected[0] = False
    flag = selected[groups] | (maximum >= 200)
    sy, sx = np.nonzero(flag)
    west, south, east, north = row['bbox_wgs84']
    lon = west+(sx+.5)*(east-west)/1600
    lat = north-(sy+.5)*(north-south)/1600
    x, y = project.transform(lon, lat)
    col = np.floor((x-t.c)/t.a).astype(int)
    line = np.floor((y-t.f)/t.e).astype(int)
    y0, y1, x0, x1 = row['bbox_yxyx']
    inside = (line >= y0) & (line < y1) & (col >= x0) & (col < x1)
    line, col = line[inside], col[inside]
    assert not np.any(expected[line, col]), row['id']
    assert np.all((m['image_dark'] | m['image_bright'])[line, col]), row['id']
    checked.append(dict(id=row['id'], flagged_raw_centres=int(inside.sum()), sha256=row['sha256']))
    print(row['id'], flush=True)
approval = read(B/'qualification_confirmation_20261110/APPROVAL.json')
assert sha(Path(approval['mask_path'])) == approval['mask_sha256']
with np.load(approval['mask_path']) as f:
    areas = {key: int(f[key+'_proposed'].sum())/1600 for key in approval['source_areas_km2']}
assert areas == approval['source_areas_km2']
assert sum(areas.values()) == 6920.196875
providers = approval['provider_areas_km2']
new_providers = dict(providers)
new_providers['Uruguay IDE national MDT'] += report['proposed_addition_km2']
result = dict(passed=True, exact_saved_exclusions=True, independent_dilation=True,
              raw_image_centre_projection='pyproj arithmetic; all flagged centres checked',
              images=checked, raw_centres_checked=sum(r['flagged_raw_centres'] for r in checked),
              accepted_source_areas_km2=areas, current_provider_areas_km2=providers,
              hypothetical_provider_areas_km2=new_providers,
              current_usgs_percent=100*providers['USGS 3DEP']/sum(providers.values()),
              hypothetical_usgs_percent=100*providers['USGS 3DEP']/sum(new_providers.values()),
              current_admission_unchanged=True, accepted_mask_sha256=approval['mask_sha256'],
              proposed_mask_sha256=report['masks_sha256'], source_grid_sha256=source['grid_sha256'],
              all_8_accepted_masks_unchanged=True, newly_admitted_area_km2=0,
              limitations='Implementation and custody checks, not independent absolute accuracy or scientific threshold calibration.')
(a.out/'REPORT.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
print(json.dumps({k: result[k] for k in ('passed', 'raw_centres_checked', 'hypothetical_usgs_percent')}))
