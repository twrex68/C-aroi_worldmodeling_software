"""Read saved canyon_r5 and references only. Never import construction/evolution.

Reuses the prior matched-light reference shader and existing gated supervisor.
Retired outputs are diagnosis witnesses, not seeds, resumed states or approvals.
"""
import hashlib
import io
import json
import os
import time
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import psutil
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import transform

from world_model.evidence.ar108.view import shade
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def identity(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            digest.update(block)
    return dict(bytes=Path(path).stat().st_size, sha256=digest.hexdigest())


def require(path, expected):
    path = Path(path)
    actual = identity(path)
    assert actual == {k: expected[k] for k in ('bytes', 'sha256')}, f'Mismatched saved evidence: {path}'
    return actual


def main(a):
    started = time.monotonic()
    assert declared.record()['declaration']['no_world_region']
    registry = a.root/'ChatGPT/world_model/obligations/REGISTRY.json'
    registry_before = identity(registry)
    assert 4294967296 <= .30*psutil.virtual_memory().total
    ancestors = {p.pid for p in psutil.Process().parents()} | {os.getpid()}
    others = []
    for process in psutil.process_iter(['pid', 'cmdline']):
        if process.pid in ancestors:
            continue
        command = ' '.join(process.info.get('cmdline') or [])
        if 'world_model.owned_process' in command:
            others.append(process.pid)
    assert not others, f'Other project owners require aggregate-resource review: {others}'
    audit = a.root/'ChatGPT/physical_model/terrain-audit-2026-11-30'
    attribution = json.loads((audit/'CEAROI_PHYS_LOG_current-source-run-attribution_v1.json').read_bytes())['rows'][0]
    assert attribution['run'] == 'canyon_r5'
    archive = Path('F:/LP-terrain/cold-archives/terrain-20261201-ar01e/remaining-0029-retired-generators.zip')
    manifest = json.loads(archive.with_suffix('.verified.json').read_bytes())
    prefix = 'FSTORE/ChatGPT/world_model/evidence/nh119/canyon_r5/out/'
    entries = {row['member']: row for row in manifest['records']}
    selected = [prefix+'BUILD.json', prefix+'terrain.npz']
    selected += [prefix+'SOURCE/'+name for name in (
        'build.py', 'terrain_history.py', 'terrain_basins.py',
        'terrain_structure.py', 'terrain_inherited.py', 'terrain_lateral.py')]
    assert all(name in entries for name in selected), 'Missing named canyon archive manifest member'
    assert sum(entries[name]['bytes'] for name in selected) < 64*1024**2
    restored = a.out/'saved-canyon'
    restored.mkdir()
    verified = []
    payloads = {}
    with ZipFile(archive) as package:
        for member in selected:
            row = entries[member]
            info = package.getinfo(member)
            assert info.file_size == row['bytes'], f'Archive size mismatch: {member}'
            raw = package.read(member)
            assert hashlib.sha256(raw).hexdigest() == row['sha256'], f'Archive SHA mismatch: {member}'
            relative = member[len(prefix):]
            destination = restored/relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(raw)
            payloads[relative] = raw
            verified.append(dict(member=member, **require(destination, row)))
    build = json.loads(payloads['BUILD.json'])
    assert hashlib.sha256(payloads['BUILD.json']).hexdigest() == attribution['build_sha256']
    assert build['family'] == 'canyon_mesa' and build['config']['inherited_body'] is True
    assert build['shape'] == [769, 769] and build['visible_shape'] == [641, 641]
    assert build['native_spacing_m'] == 50 and build['author_accepted'] is False
    assert build['terrain'] == identity(restored/'terrain.npz')
    for name, expected in build['sources'].items():
        require(restored/'SOURCE'/Path(name).name, expected)
    # No archived source is imported or executed.
    f3catalog = json.loads((a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json').read_bytes())
    f3 = Path('F:/LP-terrain')/f3catalog['approval']['path']
    require(f3, f3catalog['approval']['identity'])
    reference_root = Path('F:/LP-terrain/ChatGPT/world_model/evidence/ar108')
    summary = json.loads((reference_root/'SUMMARY.json').read_bytes())
    refs = reference_root/'source_r1/out/BOULDER-REFERENCES.json'
    require(refs, summary['boulder_sources'])
    boulder = next(row for row in json.loads(refs.read_bytes())['records'] if row['name'] == 'eldorado')
    bref = boulder['comparison']
    require(bref['path'], bref)
    with np.load(io.BytesIO(payloads['terrain.npz']), allow_pickle=False) as data:
        initial = data['initial'][::-1].copy()
        final = data['elevation'][::-1].copy()
        x, y = data['x'].copy(), data['y'].copy()
    assert initial.shape == final.shape == (641, 641)
    assert np.isfinite(initial).all() and np.isfinite(final).all()
    assert np.allclose(np.diff(x), 50) and np.allclose(np.diff(y), 50)
    with rasterio.open(f3) as dataset:
        f3z = dataset.read(1, masked=True)
        assert abs(dataset.transform.a-50) < 1e-8 and abs(dataset.transform.e+50) < 1e-8
        assert not np.ma.getmaskarray(f3z).any()
        f3z = np.asarray(f3z)
    with rasterio.open(bref['path']) as dataset:
        bz = dataset.read(1, masked=True)
        assert not np.ma.getmaskarray(bz).any()
        bx, by = transform('EPSG:4326', dataset.crs, [-105.296], [39.932])
        br, bc = dataset.index(bx[0], by[0])
        bz = np.asarray(bz)
    # A 4 km detail around the first principal corridor, chosen from its controls,
    # not by searching the generated image for an attractive patch.
    cr = int(np.argmin(abs(y[::-1]-11400.)))
    cc = int(np.argmin(abs(x-15000.)))
    centers = [(cr, cc), (cr, cc), (f3z.shape[0]//2, f3z.shape[1]//2), (br, bc)]
    arrays = [initial, final, f3z, bz]
    names = ['Saved inherited construction', 'Saved evolved terrain', 'Approved F3 fidelity control', 'Eldorado canyon reference']
    datum = float(np.percentile(initial, 2))
    rgb = [shade(z, 50., datum if i < 2 else float(np.percentile(z, 2))) for i, z in enumerate(arrays)]
    sheet = Image.new('RGB', (2070, 1510), 'white')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 25)
    small = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 19)
    draw.text((25, 12), 'Canyon r5 saved readback | no new terrain or simulation', font=font, fill='black')
    draw.text((25, 50), 'Initial and evolved views share elevation colours and light. Native 50 m geometry; no vertical exaggeration.', font=small, fill='black')
    for i in (0, 1):
        px = 25+i*700
        draw.text((px, 88), names[i]+' | 32 km context', font=small, fill='black')
        sheet.paste(Image.fromarray(rgb[i]), (px, 120))
        draw.rectangle((px+cc-40, 120+cr-40, px+cc+40, 120+cr+40), outline='black', width=2)
        draw.line((px+20, 735, px+120, 735), fill='black', width=3)
        draw.text((px+20, 706), '5 km', font=small, fill='black')
    draw.multiline_text((1430, 125), 'Read-only comparison\n\nF3: fidelity control,\nnot canyon geology.\n\nBoulder: applicable canyon /\nfront-range reference.\n\nAll lower panels show\nthe same 4 km width.\n\nNearest-pixel display zoom\nadds no elevation detail.\n\nNo author acceptance\nis inferred.', font=font, fill='black', spacing=8)
    for i, ((row, col), z) in enumerate(zip(centers, rgb)):
        piece = z[row-40:row+40, col-40:col+40]
        assert piece.shape == (80, 80, 3), f'Unavailable full comparison window: {names[i]}'
        px = 25+i*510
        draw.text((px, 815), names[i], font=small, fill='black')
        sheet.paste(Image.fromarray(piece).resize((480, 480), Image.Resampling.NEAREST), (px, 855))
        draw.line((px+20, 1300, px+140, 1300), fill='black', width=3)
        draw.text((px+20, 1269), '1 km', font=small, fill='black')
    draw.text((25, 1380), 'Manufactured canyon specimen. Retired result used as a witness only; no LP placement, restart or propagation.', font=small, fill='black')
    draw.text((25, 1420), 'Review: connected floors/walls/caps/spurs; parallel grooves; broad blank or filled areas; change caused by evolution.', font=small, fill='black')
    sheet.save(a.out/'COMPARISON.png')
    # Local engineering frame, explicitly not a world/earth georeferencing claim.
    target = a.out/'CANYON-R5-SAVED-INITIAL-AND-EVOLVED.tif'
    with rasterio.open(target, 'w', driver='GTiff', width=641, height=641,
                       count=2, dtype='float64', transform=from_origin(x[0]-25, y[-1]+25, 50, 50),
                       compress='deflate', tiled=True) as output:
        for band, z, name in [(1, initial, names[0]), (2, final, names[1])]:
            output.write(z, band)
            output.set_band_description(band, name+' (metres)')
        output.update_tags(frame='Manufactured local metric coordinates; not LP placement',
                           author_accepted='false', source_terrain_sha256=build['terrain']['sha256'])
    with rasterio.open(target) as check:
        np.testing.assert_array_equal(check.read(1), initial)
        np.testing.assert_array_equal(check.read(2), final)
    assert identity(registry) == registry_before
    delta = final-initial
    report = dict(status='SAVED_EVIDENCE_VERIFIED_AND_RENDERED', scientific_completion=False,
        author_accepted=False, new_terrain_generation=False, model_steps_executed=0,
        archived_source_executed=False, unchanged_registry=registry_before,
        verified_canyon_members=verified, build_config=build['config'], source_version='archived generating source; current modules not substituted',
        references=[dict(role='F3', path=str(f3), **identity(f3)), dict(role='Eldorado', **bref)],
        shape=[641, 641], native_pitch_m=50,
        initial_range_m=[float(initial.min()), float(initial.max())], final_range_m=[float(final.min()), float(final.max())],
        evolved_minus_initial_percentiles_m=dict(zip(['min','p1','p50','p99','max'], np.percentile(delta, [0,1,50,99,100]).tolist())),
        changed_cells=int(np.count_nonzero(delta)),
        comparison=identity(a.out/'COMPARISON.png'), diagnostic_raster=identity(target),
        worker_elapsed_seconds=time.monotonic()-started,
        visual_findings='Pending actual image inspection; no automated morphology acceptance.')
    (a.out/'READBACK.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k: report[k] for k in ('status', 'shape', 'initial_range_m', 'final_range_m', 'evolved_minus_initial_percentiles_m', 'worker_elapsed_seconds')}))


if __name__ == '__main__':
    dispatch(main)
