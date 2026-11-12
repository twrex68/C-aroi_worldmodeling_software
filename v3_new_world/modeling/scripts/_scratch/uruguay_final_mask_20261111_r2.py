"""Conservative, image-registered proposal; no source heights are changed.

Reuse the prior 25 m exclusion grid and rasterio registration. Fine brightness
flags are ambiguity exclusions, not vegetation classification or DSM weights.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
import rasterio
from PIL import Image
from rasterio.transform import Affine, from_bounds
from rasterio.warp import reproject, Resampling
from scipy.ndimage import distance_transform_edt, label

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
plan = read(B/'uruguay_final_cut_plan_20261111/out/REPORT.json')
manifest_path = B/'uruguay_final_imagery_r2_20261111/out/MANIFEST.json'
manifest = read(manifest_path)
assets = {r['id']: r for r in manifest['assets'] if 'path' in r}
assert len(assets) == 25 and not manifest['unattempted']
maskpath = B/'uruguay_final_cut_plan_20261111/out/screening_masks.npz'
assert sha(maskpath) == plan['mask_sha256']
with np.load(maskpath) as f:
    masks = {k: f[k] for k in f.files}
shape = masks['screened_candidate'].shape
t = Affine(*plan['transform'][:6])
photo = np.zeros((4, *shape), 'uint8')
flags = {k: np.zeros(shape, bool) for k in ('dark', 'bright', 'manual', 'coverage')}
# Explicit whole-feature boxes from visual review, in original image fractions.
# Boxes intentionally include context. No assertion that pale scars are mines.
boxes = {
    'r320_c1280': [(0.29, 0.91, 0.39, 1.0)],
    'r640_c1280': [(0.0, 0.0, 0.38, 0.17)],
    'r960_c1600': [(0.0, 0.15, 0.65, 0.73)],
    'r1280_c1280': [(0.40, 0.77, 0.60, 0.92)],
    'r1280_c1600': [(0.07, 0.60, 0.21, 0.73), (0.43, 0.42, 0.51, 0.49)],
    'r1280_c2240': [(0.67, 0.50, 1.0, 1.0)],
    'r1600_c1280': [(0.0, 0.42, 0.27, 0.73), (0.0, 0.79, 1.0, 1.0)],
}
tile_records = []
for ident, row in sorted(assets.items()):
    path = R/row['path']
    assert sha(path) == row['sha256']
    with Image.open(path) as im:
        rgb = np.asarray(im.convert('RGBA'))
    assert rgb.shape == (1600, 1600, 4)
    y0, y1, x0, x1 = row['bbox_yxyx']
    sl = np.s_[y0:y1, x0:x1]
    dt = t*Affine.translation(x0, y0)
    st = from_bounds(*row['bbox_wgs84'], 1600, 1600)
    maximum = rgb[:, :, :3].max(axis=2)
    components, _ = label(maximum < 55, np.ones((3, 3), bool))
    counts = np.bincount(components.ravel())
    coherent = counts >= 40  # nominal 1,000 m2 at requested 5 m sampling
    coherent[0] = False
    raw = dict(dark=coherent[components], bright=maximum >= 200,
               coverage=rgb[:, :, 3] == 255, manual=np.zeros((1600, 1600), bool))
    for left, top, right, bottom in boxes.get(ident, []):
        raw['manual'][int(top*1600):int(np.ceil(bottom*1600)),
                      int(left*1600):int(np.ceil(right*1600))] = True
    for key, src in raw.items():
        dst = np.zeros((y1-y0, x1-x0), 'uint8')
        reproject(src.astype('uint8'), dst, src_transform=st, src_crs='EPSG:4326',
                  dst_transform=dt, dst_crs=plan['crs'],
                  resampling=Resampling.min if key == 'coverage' else Resampling.max,
                  num_threads=1)
        flags[key][sl] = dst != 0
    for band in range(4):
        dst = np.zeros((y1-y0, x1-x0), 'uint8')
        reproject(rgb[:, :, band], dst, src_transform=st, src_crs='EPSG:4326',
                  dst_transform=dt, dst_crs=plan['crs'], resampling=Resampling.average,
                  num_threads=1)
        photo[band][sl] = dst
    tile_records.append(dict(id=ident, image_sha256=row['sha256'],
                             manual_boxes=boxes.get(ident, [])))
    print(ident, flush=True)

def buffer(mask, metres):
    return distance_transform_edt(~mask, sampling=25) <= metres

# Do not infer clear ground across an unobserved edge. Pad the array with
# missing imagery so this also handles the outer boundary correctly.
coverage_distance = distance_transform_edt(np.pad(flags['coverage'], 1), sampling=25)[1:-1, 1:-1]
cuts = [('coherent_dark_1000m2_75m', buffer(flags['dark'], 75)),
        ('fine_bright_75m', buffer(flags['bright'], 75)),
        ('manual_concern_100m', buffer(flags['manual'], 100)),
        ('imagery_boundary_100m', coverage_distance <= 100)]
proposed = masks['screened_candidate'].copy()
removed = dict(plan['removed_sequential_km2'])
payload = dict(masks)
for key, cut in cuts:
    removed[key] = int((proposed & cut).sum())/1600
    proposed &= ~cut
    payload[key] = cut
payload.update({f'image_{key}': value for key, value in flags.items()})
payload['proposed_addition'] = proposed
assert not (proposed & ~masks['original_candidate']).any()
assert not (proposed & masks['prior_anchor']).any()
assert np.all(flags['coverage'][proposed])
np.savez_compressed(a.out/'proposal_masks.npz', **payload)
np.savez_compressed(a.out/'registered_imagery.npz', photo=photo)
with np.load(a.out/'proposal_masks.npz') as f:
    assert all(np.array_equal(f[k], v) for k, v in payload.items())
groups, count = label(proposed, np.ones((3, 3), bool))
sizes = np.bincount(groups.ravel())[1:]/1600
area = int(proposed.sum())/1600
report = dict(status='PROPOSED_EXCLUSIONS_AWAIT_AUTHOR_CONFIRMATION',
              candidate_before_km2=plan['candidate_before_km2'],
              proposed_addition_km2=area, removed_sequential_km2=removed,
              current_admitted_km2=6920.196875, current_shortfall_km2=853.803125,
              hypothetical_admitted_km2=6920.196875+area,
              hypothetical_shortfall_km2=853.803125-area,
              components=int(count), largest_component_km2=float(sizes.max()),
              components_under_1km2_area=float(sizes[sizes < 1].sum()),
              components_at_least_1km2=int((sizes >= 1).sum()),
              dark_component_min_pixels=40, nominal_dark_component_min_m2=1000, rejected_unfiltered_mask='uruguay_final_mask_20261111', grid_spacing_m=25, global_land_target_m=50, transform=list(t), crs=plan['crs'],
              masks_sha256=sha(a.out/'proposal_masks.npz'),
              registered_imagery_sha256=sha(a.out/'registered_imagery.npz'),
              source_plan_sha256=sha(B/'uruguay_final_cut_plan_20261111/out/REPORT.json'),
              imagery_manifest_sha256=sha(manifest_path), tiles=tile_records,
              layouts=0, newly_admitted_area_km2=0,
              limitations=['5 m is requested imagery sampling, not claimed native resolution.',
                           '2017-2018 imagery and dated vector screens cannot certify every small work.',
                           'Brightness and manual boxes conservatively exclude uncertainty, not classify vegetation.',
                           '75/100/150/250 m buffers are review choices, not calibrated positional accuracy.',
                           'Cultivation and minor works remain; natural structure extraction and no-copy checks are required.',
                           'Photogrammetric DTM lineage and one seam witness do not certify absolute accuracy.',
                           'Gross area precedes patch-selection losses; the 144 km2 accepted anchor is unchanged.'])
(a.out/'REPORT.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps({k: report[k] for k in ('proposed_addition_km2', 'hypothetical_shortfall_km2',
                                      'components', 'largest_component_km2', 'removed_sequential_km2')}))
