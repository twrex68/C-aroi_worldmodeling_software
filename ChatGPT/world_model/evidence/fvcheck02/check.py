"""Display-only proof using the exact original F3 render functions and crop.

No constructor or terrain evolution is imported or called. Read-only native
elevation/stage arrays reproduce the frozen approved PNG or the check stops.
"""
import json
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import rasterio

from world_model.safe_io import file_identity
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch


def verified(path, expected):
    path = Path(path)
    actual = file_identity(path)
    assert actual == {k: expected[k] for k in ('bytes', 'sha256')}, f'Identity mismatch: {path}'
    return actual


def main(a):
    started = time.monotonic()
    assert declared.record()['declaration']['no_world_region']
    registry = a.root/'ChatGPT/world_model/obligations/REGISTRY.json'
    registry_identity = file_identity(registry)
    catalog_path = a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json'
    catalog = json.loads(catalog_path.read_bytes())
    store = Path('F:/LP-terrain')
    terrain = store/catalog['approval']['path']
    reference = store/catalog['reference_view']['path']
    terrain_identity = verified(terrain, catalog['approval']['identity'])
    reference_identity = verified(reference, catalog['reference_view']['identity'])
    render_sources = {}
    # Verify all renderer modules/dependencies before importing their existing
    # original functions. Their main/build entry points are never called.
    for relative in ('ChatGPT/world_model/evidence/fv32/map.py',
                     'ChatGPT/world_model/evidence/fv31/map.py',
                     'ChatGPT/world_model/evidence/fv30/map.py',
                     'ChatGPT/world_model/evidence/fv30/scout.py',
                     'v3_new_world/modeling/scripts/cearoi_native_geom_v1.py'):
        render_sources[relative] = verified(a.root/relative, catalog['sources'][relative]['identity'])
    with rasterio.open(terrain) as dataset:
        assert dataset.count == 2 and dataset.shape == (440, 520)
        assert dataset.descriptions == ('Terrain or bed elevation (m)', 'Water surface (m)')
        assert dataset.transform.a == 50 and dataset.transform.e == -50
        assert dataset.transform.b == dataset.transform.d == 0
        # Full native read: no out_shape, resampling, overview selection, filter
        # or conversion of heights. Band one is terrain/bed, not water stage.
        values = dataset.read()
        metadata = dict(shape=list(dataset.shape), bands=list(dataset.descriptions),
                        dtype=str(values.dtype), transform=list(dataset.transform),
                        available_overviews=dataset.overviews(1), used_overview=False,
                        terrain_band=1, pixel_spacing_m=50, source_crs=dataset.crs.to_wkt())
    assert np.isfinite(values).all() and np.all(values[0] != -9999)
    before = values.copy()
    values.setflags(write=False)
    from world_model.evidence.fv32 import map as original
    renderer = original.previous_renderer()
    blank = np.zeros(values.shape[1:], bool)
    contoured = renderer.palette.paint(values, blank, blank)
    reproduced, checked = original.physical_relief(values, renderer, contoured)
    approved = Image.open(reference).convert('RGB')
    actual_rgb = np.asarray(reproduced)
    expected_rgb = np.asarray(approved)
    difference = np.abs(actual_rgb.astype(np.int16)-expected_rgb.astype(np.int16))
    exact = bool(np.array_equal(actual_rgb, expected_rgb))
    comparison = dict(pixel_exact=exact, unequal_rgb_values=int(np.count_nonzero(difference)),
                      maximum_rgb_channel_difference=int(difference.max()),
                      native_pixels=list(approved.size), original_noncontour_checks=checked)
    (a.out/'PIXEL-CHECK.json').write_text(json.dumps(comparison, indent=2)+'\n', encoding='utf-8')
    assert exact, 'Original rendering does not reproduce approved image; stop without acceptance'
    np.testing.assert_array_equal(values, before)
    assert original.DETAIL == (4, 292, 134, 357)
    original_detail = approved.crop(original.DETAIL)
    detail_function = original.wall_detail(values, renderer)
    # The historical wall helper allows one RGB rounding level relative to the
    # approved whole-image crop; the proof below uses the approved crop exactly.
    detail_delta = np.abs(np.asarray(detail_function).astype(int)-np.asarray(original_detail).astype(int))
    assert detail_delta.max() <= 1
    from world_model.evidence.ar108.view import shade as generic_shade
    old_rgb = generic_shade(values[0], 50., float(np.percentile(values[0], 2)))
    old_detail = Image.fromarray(old_rgb).crop(original.DETAIL)
    sheet = Image.new('RGB', (1140, 1110), 'white')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 24)
    small = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 18)
    draw.text((25, 12), 'F3 display verification | exact preserved approved sample', font=font, fill='black')
    draw.text((25, 50), 'Native 50 m elevations unchanged. Original renderer reproduces every approved RGB pixel.', font=small, fill='black')
    for x, label, image in [(25, 'Preserved approved image', approved),
                            (595, 'Reproduced from verified terrain band 1', reproduced)]:
        draw.text((x, 92), label, font=small, fill='black')
        sheet.paste(image, (x, 125))
        # Original published wall detail and the previous incorrect NE detail.
        draw.rectangle((x+4, 125+292, x+134, 125+357), outline='black', width=2)
        draw.rectangle((x+260, 125+40, x+340, 125+120), outline='#B23810', width=2)
        draw.line((x+20, 540, x+120, 540), fill='black', width=3)
        draw.text((x+20, 511), '5 km', font=small, fill='black')
    draw.text((25, 585), 'Black = original southwest wall detail; red = prior northeast comparison crop.', font=small, fill='black')
    for x, label, image in [(25, 'Original approved wall detail | original display', original_detail),
                            (595, 'Same wall pixels | previous comparison display', old_detail)]:
        draw.text((x, 645), label, font=small, fill='black')
        sheet.paste(image.resize((520, 260), Image.Resampling.NEAREST), (x, 685))
        draw.line((x+20, 915, x+180, 915), fill='black', width=3)
        draw.text((x+20, 887), '2 km', font=small, fill='black')
    draw.text((25, 977), 'Both lower panels: 130 x 65 source cells = 6.5 x 3.25 km; 4x nearest-pixel display.', font=small, fill='black')
    draw.text((25, 1013), 'Previous display changed palette, datum, light direction and shoreline-normal handling.', font=small, fill='black')
    draw.text((25, 1049), 'No elevation smoothing, resampling or terrain generation. Canyon improvement is not established.', font=small, fill='black')
    sheet.save(a.out/'F3-DISPLAY-VERIFICATION.png')
    # Direct reusable pixels, with no overlays or relighting, at the original
    # review's declared 4x display enlargement.
    original_detail.resize((520, 260), Image.Resampling.NEAREST).save(a.out/'APPROVED-F3-WALL-DETAIL-4X.png')
    assert file_identity(registry) == registry_identity
    assert file_identity(terrain) == terrain_identity and file_identity(reference) == reference_identity
    record = dict(status='APPROVED_F3_DISPLAY_REPRODUCED_EXACTLY', **comparison,
        terrain_identity=terrain_identity, approved_reference_identity=reference_identity,
        catalog_identity=file_identity(catalog_path), renderer_sources=render_sources,
        raster=metadata, height_arrays_unchanged=True, original_detail_box=list(original.DETAIL),
        detail_extent_m=[6500, 3250], detail_display_enlargement=4,
        previous_comparison_box=[260,40,340,120], previous_comparison_extent_m=[4000,4000],
        known_display_differences=['Different crop from approved detail', 'Opposite row-gradient light sign',
                                  'Different elevation-colour stops and datum offset', 'Missing separate land/water palette and normals'],
        reference_withdrawal='cr02 comparison is not a faithful reproduction of the approved F3 display; do not use it to release the next terrain test',
        canyon_improvement_demonstrated=False, terrain_generation=False, model_steps=0,
        registry_unchanged=registry_identity,
        image=file_identity(a.out/'F3-DISPLAY-VERIFICATION.png'), elapsed_seconds=time.monotonic()-started)
    (a.out/'DISPLAY-CHECK.json').write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k:record[k] for k in ('status','pixel_exact','unequal_rgb_values','maximum_rgb_channel_difference','elapsed_seconds')}))


if __name__ == '__main__':
    dispatch(main)
