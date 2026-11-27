"""Measure the author-approved GLO-30 level-plain references at matching 50 m support."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import traceback

import numpy as np
from affine import Affine
from rasterio.transform import array_bounds
from rasterio.warp import reproject, transform_bounds, Resampling

from world_model.reference_use import SURFACE_SCALARS
from world_model.surface_scalar_reference import KEYS, level_plain_scalars


SITES = ('eu_alfold', 'sa_pampas', 'au_riverine')
MASKS = 'lq18/mask_r1/out/MASKS.json'
SCREEN = 'lv18/screen_r1/out/SCREEN.json'
SPECS = 'lv18/WINDOWS.json'
BARE = 'lb19/measure_r2/out/LEVEL_BANK.json'
SIGNED = {MASKS:'d86bf764ff88af8ff6a692028f37584c8e1098f037b3ef4a01062ec0ba00f21b',
          SCREEN:'c79b5808cd249203df7b604e691b70f979c481131aa52a53d8208cc7dab1dee8',
          SPECS:'3b7f85a0ef96e07077487760fae834c11a7b771b3108f40740f636283dd13af2',
          BARE:'22da746df0c7246eec6a2c1cacd6997152d2dbf264d99c5f0fec741a07bd62c3'}


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def identity(path, root):
    return dict(path=path.relative_to(root).as_posix(), sha256=sha(path))


def frame(dem, cover, meta, bbox):
    """Require all four bilinear contributors at each 10 m sample and all 25 samples per 50 m cell."""
    original = Affine(*meta['transform'][:6])
    lon = (bbox[0] + bbox[2]) / 2
    lat = (bbox[1] + bbox[3]) / 2
    local = f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m +no_defs'
    bounds = transform_bounds(meta['crs'], local, *array_bounds(*dem.shape, original), densify_pts=21)
    left = math.ceil((bounds[0] + 120) / 10) * 10
    top = math.floor((bounds[3] - 120) / 10) * 10
    width, height = int((bounds[2]-120-left)//50), int((top-bounds[1]-120)//50)
    target = Affine(10, 0, left, 0, -10, top)
    def project(values):
        dst = np.zeros((height*5, width*5), np.float32)
        reproject(values.astype(np.float32), dst, src_crs=meta['crs'], dst_crs=local,
                  src_transform=original, dst_transform=target, resampling=Resampling.bilinear)
        return dst.reshape(height, 5, width, 5)
    # Invalid heights cannot influence a reported statistic: their interpolation
    # neighbourhood and any 50 m aggregate touching it are both excluded.
    valid = np.isfinite(dem) & (cover > 0) & ~np.isin(cover, [50,70,80,90,95])
    valid[[0,-1],:] = False
    valid[:,[0,-1]] = False
    projected = project(np.where(np.isfinite(dem), dem, 0.)).mean(axis=(1,3), dtype=np.float64)
    def complete(mask):
        # Interpolate *invalidity*, not validity: even a tiny positive weight
        # cannot round onto the accepted 1.0 value. Outside the raster is masked
        # by requiring coverage separately.
        return (project(~mask) == 0.).all(axis=(1,3))
    covered = (project(np.ones(dem.shape, bool)) > .999999).all(axis=(1,3))
    ground = covered & complete(valid)
    trees_removed = ground & complete(valid & (cover != 10))
    return projected, ground, trees_removed, [50.,0.,left,0.,-50.,top]


def run(args):
    real = Path(os.environ['CEAROI_ROOT'])
    model = args.root / 'ChatGPT/world_model'
    ev = model / 'evidence'
    summaries = {}
    for name, expected in SIGNED.items():
        assert sha(ev/name) == expected
        summaries[name] = json.loads((ev/name).read_bytes().decode('utf-8-sig'))
    rules = model/'obligations/records/AUTHOR_ANSWERS_2026-11-23.md'
    registered = model/'profiles/level_plain_registered_ranges_v1.json'
    assert sha(registered) == '7166563779e6c1dfed7b663fd48127803d60415ef87582a04e87bec8e9990568'
    current = json.loads(registered.read_bytes())['referee_ranges']
    examples = {}
    for site in SITES:
        mask = summaries[MASKS]['windows'][site]
        screen = summaries[SCREEN]['windows'][site]
        spec = summaries[SPECS]['targets'][site]
        dem_path = real / screen['grid']
        cover_path = real / 'ChatGPT/world_model/evidence/lq18/fetch_r1/out' / site / 'LC.npy'
        assert sha(dem_path) == screen['npy_sha256'] == mask['dem_sha256']
        assert sha(cover_path) == mask['lc_sha256']
        meta = dem_path.with_name('GRID.json')
        dem, cover = np.load(dem_path, allow_pickle=False), np.load(cover_path, allow_pickle=False)
        assert dem.shape == cover.shape and np.isfinite(dem).all()
        z, base, treeless, transform = frame(dem, cover, json.loads(meta.read_bytes().decode('utf-8-sig')), spec['bbox'])
        contract = dict(schema='surface-scalar-reference-v1', source_kind='DSM', permitted_uses=[SURFACE_SCALARS],
            no_raw_patch_export=True, confidence='canopy_sensitive', absolute_error_sigma_m=None,
            mask_rule='all_contributing_cells_eligible', licence=spec['licence'], datum=spec['datum'],
            attribution=spec['provider'], works_limit=mask['works_limitation'], cover_date='ESA WorldCover 2021 v200',
            source_evidence=[identity(path, real) for path in (dem_path, cover_path, meta)]+[identity(ev/MASKS,args.root)],
            acceptance_evidence=[identity(rules,args.root), identity(ev/'lq18/APPROVAL.json',args.root)])
        examples[site] = dict(title=spec['title'], source_window_area_km2=screen['area_km2'],
            contract=contract, metric_transform=transform, shape=list(z.shape),
            **level_plain_scalars(z,base,treeless,transform,contract))
    bare = summaries[BARE]['examples']
    baseline = {}
    for key, old in current.items():
        ends = [v['conditioning_ranges'][key]['observed_range'] for v in bare.values()]
        baseline[key] = [min(t[0] for t in ends), max(t[1] for t in ends)]
        np.testing.assert_allclose(baseline[key], old, rtol=0, atol=0)
    proposed = {}
    for key in KEYS:
        bands = [e['treeless'][key]['observed_range'] for e in examples.values()]
        present = [r for r in bands if r is not None]
        proposed[key] = [min([current[key][0]]+[r[0] for r in present]),max([current[key][1]]+[r[1] for r in present])]
    report = dict(schema='level-plain-scalar-grade-comparison-v1', sites=examples, bare_earth_sites=list(bare),
        measured_sources={k:v for k,v in SIGNED.items()}, registered=baseline,
        seven_site_observed_ranges=proposed, scientific_acceptance=False, ranges_registered=False)
    (args.out/'SCALARS.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='utf-8')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for key in ('root','work','out'):
        p.add_argument('--'+key, type=Path, required=True)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
