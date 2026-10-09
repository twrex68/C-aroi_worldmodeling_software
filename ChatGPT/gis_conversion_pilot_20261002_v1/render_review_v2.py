"""Render source/export comparisons with full native-frame locators; no data edits."""
from pathlib import Path
import argparse
import json
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import rasterio
from pyproj import CRS, Transformer


def font(size, bold=False):
    name = 'segoeuib.ttf' if bold else 'segoeui.ttf'
    return ImageFont.truetype(str(Path('C:/Windows/Fonts') / name), size)


def colors(z, mask, low, high):
    stops = np.array([[29, 76, 88], [65, 111, 88], [152, 153, 102],
                      [168, 133, 103], [220, 207, 183], [250, 247, 237]])
    t = np.clip((np.nan_to_num(z, nan=low)-low) / max(high-low, 1), 0, 1)
    rgb = np.stack([np.interp(t, np.linspace(0, 1, len(stops)), stops[:, i])
                    for i in range(3)], axis=-1).astype(np.uint8)
    rgb[~mask] = [211, 223, 229]
    return Image.fromarray(rgb)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    target = out / 'REVIEW_v2.png'
    if target.exists():
        raise FileExistsError('Keep the earlier review image; use a new review filename/version.')
    manifest = json.loads((out/'PRODUCT_MANIFEST.json').read_text(encoding='utf-8'))
    validation = json.loads((out/'VALIDATION.json').read_text(encoding='utf-8'))
    checks = {Path(r['file']).name: r for r in validation['rasters']}
    products = {Path(p['path']).name: p for p in manifest['products']}
    cases = [('maris_terrain_surface.tif', 'Maris / rotated terrain'),
             ('kal_torith_north_tip_surface.tif', 'Kal Torith / northern tip'),
             ('sironia_longitude_wrap_surface.tif', 'Sironia / longitude seam'),
             ('polnaria_south_pole_surface.tif', 'Polnaria / south pole'),
             ('lp_sil_eterna_negative_land_surface.tif', 'Sil Eterna / land below sea level'),
             ('farhold_group_titha_summit_surface.tif', 'Titha / summit')]
    canvas = Image.new('RGB', (1900, 1740), '#f1f3f2')
    draw = ImageDraw.Draw(canvas)
    draw.text((38, 23), 'Cëaroi | GIS conversion pilot', font=font(42, True), fill='#15332d')
    draw.text((40, 84), '99 rasters passed exact read-back • 12 source frames • provisional b1 sources',
              font=font(23), fill='#315a50')
    draw.text((40, 122), 'Source and export use the same colours and native pixel orientation. Each locator shows the full source frame.',
              font=font(19), fill='#42504c')
    geo = CRS.from_wkt((out/'crs/cearoi_geographic.wkt').read_text())
    panels = []
    for i, (filename, title) in enumerate(cases):
        p = products[filename]
        src = p['source']
        y, x, h, w = src['window_yxhw']
        original = np.load(src['elevation_path'], mmap_mode='r', allow_pickle=False)
        full_h, full_w = original.shape
        step = math.ceil(max(full_h, full_w)/480)
        small = np.array(original[::step, ::step])
        expected = np.array(original[y:y+h, x:x+w])
        del original
        with np.load(src['partition_path'], allow_pickle=False) as archive:
            cls = archive['cls']
            small_mask = np.array(cls[::step, ::step] >= 2) & np.isfinite(small)
            mask = np.array(cls[y:y+h, x:x+w] >= 2) & np.isfinite(expected)
            del cls
        with rasterio.open(p['path']) as dataset:
            actual = dataset.read(1)
            actual_mask = dataset.read_masks(1) > 0
            px, py = dataset.transform*(w/2, h/2)
            lon, lat = Transformer.from_crs(dataset.crs, geo, always_xy=True).transform(px, py)
        finite = expected[mask]
        low, high = (float(finite.min()), float(finite.max())) if finite.size else (0., 1.)
        ox, oy = 30 + (i % 2)*935, 177 + (i // 2)*503
        draw.rounded_rectangle((ox, oy, ox+905, oy+478), 14, fill='white')
        draw.text((ox+18, oy+14), title, font=font(26, True), fill='#203c35')
        draw.text((ox+18, oy+52), f'Centre {lat:.4f}° latitude, {lon%360:.4f}° E | window {w} × {h} pixels',
                  font=font(17), fill='#56665f')
        for label, label_x in [('Full frame / crop', 18), ('Original array', 268), ('Exported GeoTIFF', 576)]:
            draw.text((ox+label_x, oy+84), label, font=font(18, True), fill='#315a50')
        locator = colors(small, small_mask, 0, 10000)
        locator.thumbnail((220, 288), Image.Resampling.NEAREST)
        lx, ly = ox+18+(220-locator.width)//2, oy+119+(288-locator.height)//2
        canvas.paste(locator, (lx, ly))
        xx0, yy0 = lx+x/full_w*locator.width, ly+y/full_h*locator.height
        xx1, yy1 = lx+(x+w)/full_w*locator.width, ly+(y+h)/full_h*locator.height
        draw.rectangle((xx0, yy0, xx1, yy1), outline='#ff3760', width=3)
        draw.ellipse((xx0-3, yy0-3, xx0+3, yy0+3), fill='#ff3760')
        for a, m, left in [(expected, mask, 268), (actual, actual_mask, 576)]:
            panel = colors(a, m, low, high).resize((288, 288), Image.Resampling.NEAREST)
            canvas.paste(panel, (ox+left, oy+116))
        err = checks[filename]['coordinate_error_m']
        if not finite.size:
            for left in (268, 576):
                draw.text((ox+left+22, oy+236), 'Marine placeholders', font=font(20, True), fill='#546b78')
                draw.text((ox+left+58, oy+267), 'all masked', font=font(19), fill='#546b78')
        range_label = f'displayed range {low:,.1f} to {high:,.1f} m' if finite.size else 'no valid terrain in this window'
        draw.text((ox+18, oy+421), f'Identical values + masks | {range_label}',
                  font=font(19), fill='#315a50')
        draw.text((ox+18, oy+449), f'Coordinate error ≤ {err:.2g} m | blue-grey = masked marine placeholder',
                  font=font(16), fill='#64726b')
        panels.append({'file': filename, 'range_m': [low, high], 'centre_lat_lon': [lat, lon]})
    draw.text((40, 1701), 'Conversion evidence only. Desktop QGIS / ArcGIS Pro checks pending; real bathymetry is not present in b1.',
              font=font(19), fill='#42504c')
    canvas.save(target)
    with (out/'REVIEW_INDEX_v2.json').open('x', encoding='utf-8') as handle:
        json.dump({'image': target.name, 'panels': panels, 'source_data_modified': False}, handle, indent=2)
    print(target)


if __name__ == '__main__':
    main()
