"""Full native coupled-canyon comparison; original F3 renderer remains immutable.

REUSE CHECK: cw02/render.py already exports native arrays and verifies the exact
F3 display. Preserve that historical renderer; adapt its captions for this
coupled test and add saved dominant-receiver diagnostics. PLAN.txt records scope.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import rasterio
from rasterio.transform import from_origin

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    catalog = json.loads((a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json').read_bytes())
    store = Path('F:/LP-terrain')
    path = store/catalog['approval']['path']
    reference = store/catalog['reference_view']['path']
    assert file_identity(path) == catalog['approval']['identity']
    assert file_identity(reference) == catalog['reference_view']['identity']
    from world_model.evidence.fv32 import map as original
    renderer = original.previous_renderer()
    with rasterio.open(path) as ds:
        assert ds.shape == (440, 520) and ds.transform.a == 50 and ds.transform.e == -50
        values = ds.read()
    blank = np.zeros((440, 520), bool)
    painted = renderer.palette.paint(values, blank, blank)
    exact, _ = original.physical_relief(values, renderer, painted)
    approved = Image.open(reference).convert('RGB')
    np.testing.assert_array_equal(np.asarray(exact), np.asarray(approved))
    approved.save(a.out/'F3-UNCHANGED.png')
    with np.load(a.out/'SURFACES.npz', allow_pickle=False) as data:
        surfaces = {name:data[name].copy() for name in data.files}
    images = {}
    transform = from_origin(-25., 32025., 50., 50.)
    for name, surface in surfaces.items():
        assert surface.shape == (641, 641)
        z = surface[::-1].copy()
        values = np.stack((z, np.full(z.shape, -9999.)))
        blank = np.zeros(z.shape, bool)
        painted = renderer.palette.paint(values, blank, blank)
        image, _ = original.physical_relief(values, renderer, painted)
        assert image.size == (641, 641)
        np.testing.assert_array_equal(z, surface[::-1])
        image.save(a.out/(name.upper()+'-FULL-50m.png'))
        images[name] = image
        target = a.out/(name.upper()+'-50m.tif')
        with rasterio.open(target, 'w', driver='GTiff', width=641, height=641,
                           count=1, dtype='float64', transform=transform,
                           compress='DEFLATE', predictor=3) as ds:
            ds.write(z, 1)
            ds.set_band_description(1, 'Terrain elevation (m); local manufactured fixture')
            ds.update_tags(native_spacing_m='50', status='Unqualified bounded comparison',
                           coordinate_frame='Local metres; no Earth or LP georeferencing')
        with rasterio.open(target) as ds:
            np.testing.assert_array_equal(ds.read(1), z)
            assert ds.transform == transform and ds.crs is None

    # One source pixel per display pixel throughout, including F3.
    canvas = Image.new('RGB', (1337, 1320), 'white')
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 23)
    small = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 17)
    draw.text((20, 12), 'Whole-window coupled canyon | ONE candidate, unqualified', font=font, fill='black')
    draw.text((20, 44), 'Both windows: 32 x 32 km between outer cell centers; 641 x 641 native samples at 50 m.', font=small, fill='black')
    draw.text((20, 69), 'Original F3 light and absolute elevation palette. No post-process/display smoothing or vertical exaggeration.', font=small, fill='black')
    for name, label, px in (('baseline', 'BEFORE | exact saved initial construction', 20),
                            ('candidate', 'AFTER | coupled 200 / 100 / 50 m construction', 676)):
        draw.text((px, 101), label, font=small, fill='black')
        canvas.paste(images[name], (px, 128))
        draw.line((px, 784, px+100, 784), fill='black', width=3)
        draw.text((px+110, 774), '5 km', font=small, fill='black')
    draw.text((20, 814), 'CONFIRMED F3 v5 | original 26 x 22 km coverage, unchanged pixels and same physical scale', font=small, fill='black')
    canvas.paste(approved, (20, 845))
    draw.text((568, 850), 'F3 is not stretched to a fabricated 32 km extent.', font=small, fill='black')
    draw.text((568, 881), '72 coupled updates; no height noise or added texture.', font=small, fill='black')
    draw.text((568, 912), 'This comparison cannot establish production readiness.', font=small, fill='black')
    draw.text((568, 943), 'Reject ribbons, grooves or unnatural whole-window forms.', font=small, fill='black')
    canvas.save(a.out/'FULL-COMPARISON.png')
    with np.load(a.out/'DRAINAGE.npz', allow_pickle=False) as data:
        ids = data['terminal_id'][::-1]
        area = data['area_m2'][::-1]
        convergence = data['convergence'][::-1]
    base = np.asarray(images['candidate']).astype(float)
    colors = np.stack([((ids*factor+offset)%191)+32 for factor, offset in ((37, 5), (73, 11), (113, 17))], axis=-1)
    basins = (.65*base+.35*colors).astype('uint8')
    divides = np.zeros(ids.shape, bool)
    divides[1:] |= ids[1:] != ids[:-1]
    divides[:, 1:] |= ids[:, 1:] != ids[:, :-1]
    basins[divides] = (.4*basins[divides]+.6*np.array([255, 255, 255])).astype('uint8')
    flow = base.copy()
    use = (area >= 40000.) & (convergence >= .25)
    flow[use] = .25*flow[use]+.75*np.array([15., 100., 200.])
    overlay = Image.new('RGB', (1337, 775), 'white')
    od = ImageDraw.Draw(overlay)
    od.text((20, 12), 'Coupled candidate | organization checks, not terrain acceptance', font=font, fill='black')
    od.text((20, 48), 'Dominant downhill receiver basins / divides', font=small, fill='black')
    od.text((676, 48), 'Area >= 0.04 sq km and convergence >= 0.25', font=small, fill='black')
    overlay.paste(Image.fromarray(basins), (20, 79))
    overlay.paste(Image.fromarray(flow.astype('uint8')), (676, 79))
    od.text((20, 736), 'Both full native 32 km windows. Full runoff uses multiple receivers; colors show only the dominant route.', font=small, fill='black')
    overlay.save(a.out/'DRAINAGE-REVIEW.png')
    (a.out/'DISPLAY.json').write_text(json.dumps(dict(
        f3_pixel_exact=True, f3_unequal_pixels=0, f3_identity=catalog['approval']['identity'],
        approved_reference_identity=catalog['reference_view']['identity'],
        native_spacing_m=50, source_cells_per_display_pixel=1,
        canyon_shape=[641, 641], canyon_center_span_m=[32000, 32000],
        f3_shape=[440, 520], f3_outer_extent_m=[26000, 22000],
        display_geometry_resampled=False, multiresolution_construction=True, geotiff_readback_exact=True,
        gis_python=__import__('sys').executable), indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
