"""Create immutable display relief from checked geographic terrain and pin native review points."""
import math
import os
from pathlib import Path
import tempfile
from xml.etree import ElementTree as ET

import numpy as np
from pyproj import CRS, Proj
import rasterio
from rasterio.enums import ColorInterp
from rasterio.windows import Window

from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.wa33.common import dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
STORE = Path('F:/LP-terrain')
RADIUS = 10512070.
FRAME = 'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
PROJECT = Proj('+proj=lcc +lat_0=70 +lat_1=70 +lon_0=68 +R=10512070 +units=m +no_defs')
COLORS = (ColorInterp.red, ColorInterp.green, ColorInterp.blue, ColorInterp.alpha)

def geographic_crs_is_cearoi(crs):
    crs = CRS.from_wkt(crs.to_wkt())
    return (crs.is_geographic and crs.ellipsoid.semi_major_metre == RADIUS
            and crs.ellipsoid.semi_minor_metre == RADIUS and crs.prime_meridian.longitude == 0.
            and all(abs(axis.unit_conversion_factor - math.pi/180.) < 1.e-12 for axis in crs.axis_info))


def pinned(rec):
    release = rec['release']
    assert file_identity(STORE / release['manifest'])['sha256'] == release['sha256']
    return load_json(STORE / release['manifest'])['files']


def signed(relative, files):
    assert file_identity(STORE / relative) == files[relative], relative
    return STORE / relative


def rgba(z, stage, expanded, transform, upper, elevation_range):
    valid = np.isfinite(z)
    cardinal = (expanded[1:-1, 2:], expanded[1:-1, :-2],
                expanded[2:, 1:-1], expanded[:-2, 1:-1])
    right, left, bottom, top = (np.where(np.isfinite(adjacent), adjacent, z) for adjacent in cardinal)
    latitude = upper + (np.arange(z.shape[0]) + .5) * transform.e
    ew = RADIUS * math.radians(transform.a) * np.cos(np.radians(latitude))
    ns = RADIUS * math.radians(-transform.e)
    east = np.nan_to_num((right-left) / (2.*ew[:, None]))
    south = np.nan_to_num((bottom-top) / (2.*ns))
    light = np.clip((.67 - .50*east - .54*south) / np.sqrt(1.+east**2+south**2), .16, 1.)
    low, high = elevation_range
    value = np.clip((np.where(valid, z, low) - low)/(high-low), 0., 1.)
    tint = np.array([157., 175., 137.])[:, None, None] + (
        np.array([66., 49., 81.])[:, None, None] * value)
    water = np.isfinite(stage)
    tint *= .66 + .52*light
    rgb = np.where(water, np.array([65, 104, 128])[:, None, None], tint).astype('uint8')
    result = np.empty((4, *z.shape), 'uint8')
    result[:3] = np.where(valid | water, rgb, 0)
    result[3] = np.where(valid | water, 255, 0)
    return result


def relief_numeric(source, geometry, files, geometry_key, prefix, elevation_range, work):
    geom = load_json(signed(geometry, files))
    tiles = geom[geometry_key]
    shaded, medians, count = {}, [], 0
    color_vrt = work / (Path(prefix).name + '-relief.vrt')
    with rasterio.open(source) as dataset:
        assert dataset.count == 2 and geographic_crs_is_cearoi(dataset.crs)
        vrt = ET.Element('VRTDataset', rasterXSize=str(dataset.width), rasterYSize=str(dataset.height))
        ET.SubElement(vrt, 'SRS').text = dataset.crs.to_wkt()
        ET.SubElement(vrt, 'GeoTransform').text = ','.join(map(str, dataset.transform.to_gdal()))
        bands = []
        for index, label in enumerate(('Red', 'Green', 'Blue', 'Alpha'), 1):
            element = ET.SubElement(vrt, 'VRTRasterBand', dataType='Byte', band=str(index))
            ET.SubElement(element, 'ColorInterp').text = label
            bands.append(element)
        for item in tiles:
            offset_r, offset_c = item['offset']
            height, width = item['shape']
            origin = Window(offset_c, offset_r, width, height)
            approx = dataset.window_transform(origin)
            src_name = item['name']
            relative = (source.parent.relative_to(STORE) / src_name).as_posix()
            with rasterio.open(signed(relative, files)) as numerical:
                terrain, stage = numerical.read()
                transform = numerical.transform
                assert numerical.shape == (height, width)
                assert transform.almost_equals(approx, precision=1.e-9)
                assert geographic_crs_is_cearoi(numerical.crs)
            halo = Window(offset_c-1, offset_r-1, width+2, height+2)
            expanded = dataset.read(1, window=halo, boundless=True, fill_value=np.nan)
            np.testing.assert_array_equal(expanded[1:-1, 1:-1], terrain)
            rgb = rgba(terrain, stage, expanded, transform, transform.f, elevation_range)
            count += int((rgb[3] > 0).sum())
            name = 'relief-' + src_name
            path = work / name
            assert not path.exists()
            with rasterio.open(path, 'w', driver='GTiff', count=4, dtype='uint8',
                               width=width, height=height, crs=dataset.crs, transform=transform,
                               tiled=True, blockxsize=128, blockysize=128, compress='deflate') as dest:
                dest.colorinterp = COLORS
                dest.write(rgb)
                dest.update_tags(source_sha256=files[relative]['sha256'],
                                 purpose='Display relief, original numeric terrain in separate layer',
                                 sphere_radius_m=str(int(RADIUS)), elevation_exaggeration='1')
            with rasterio.open(path) as check:
                np.testing.assert_array_equal(check.read(), rgb)
            shaded[prefix + '/' + name] = (path, file_identity(path))
            for index, element in enumerate(bands, 1):
                node = ET.SubElement(element, 'SimpleSource')
                ET.SubElement(node, 'SourceFilename', relativeToVRT='1').text = name
                ET.SubElement(node, 'SourceBand').text = str(index)
                ET.SubElement(node, 'SrcRect', xOff='0', yOff='0', xSize=str(width), ySize=str(height))
                ET.SubElement(node, 'DstRect', xOff=str(offset_c), yOff=str(offset_r),
                              xSize=str(width), ySize=str(height))
            medians.append(float(np.mean(rgb[0, rgb[3] > 0])))
        ET.ElementTree(vrt).write(color_vrt, encoding='utf-8', xml_declaration=True)
    raster = prefix + '/' + color_vrt.name
    shaded[raster] = (color_vrt, file_identity(color_vrt))
    assert min(medians) > 0.
    return shaded, dict(raster=raster, cells=count, tile_count=len(tiles))


def native_xy(tf, native, fine=None, subdivision=None):
    where = np.asarray(native, dtype='float64')
    if fine is not None:
        where += (np.asarray(fine) + .5) / subdivision - .5
    lat, lon = tf.latlon(*where)
    return float(lon), float(lat)


def point(tf, source, native, fine=None, subdivision=None, expect=None):
    x, y = native_xy(tf, native, fine, subdivision)
    with rasterio.open(source) as dataset:
        r, c = dataset.index(x, y)
        xy = dataset.xy(r, c)
        sample = next(dataset.sample([xy]))
        assert geographic_crs_is_cearoi(dataset.crs)
    values = [float(value) if np.isfinite(value) else None for value in sample]
    assert any(value is not None for value in values), (source, native, fine)
    if expect is not None:
        np.testing.assert_allclose([v if v is not None else np.nan for v in values], expect,
                                   atol=1.e-7, rtol=0.)
    return dict(native_yx=list(native), geographic_xy=list(xy), expected_map_xy=list(PROJECT(*xy)),
                expected_values=values)


def bookmark(tf, label, native, across_km, detail):
    x, y = native_xy(tf, native)
    latitude = math.radians(y)
    dx = math.degrees(across_km*1000./(2.*RADIUS*math.cos(latitude)))
    dy = math.degrees(across_km*1000./(2.*RADIUS))
    boundary = [(x+ew*dx, y+ns*dy) for ew, ns in
                ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1))]
    positions = np.array([PROJECT(*q) for q in boundary])
    return dict(name=label, center_native_yx=list(native), detail=detail,
                geographic_perimeter=boundary, expected_map_bounds=[*positions.min(axis=0), *positions.max(axis=0)])


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=root)
    registry = declared.record()['registry_sha256']
    ls = load_json(HERE.parent/'ls45/export_r1/out/PUBLISHED.json')
    ls_check = load_json(HERE.parent/'ls45/verify_r1/out/VERIFIED.json')
    lh = load_json(HERE.parent/'lh37/export_r3/out/PUBLISHED.json')
    lh_check = load_json(HERE.parent/'lh37/readback_r3/out/CHECK.json')
    ph = load_json(HERE.parent/'ph37/overlap_r1/out/INTEGRABLE.json')
    ph_check = load_json(HERE.parent/'ph37/partialview_r1/out/CHECK.json')
    assert all(rec['status'] == 'PASS' and rec['registry'] == registry for rec in (ls, lh, ph, ls_check, lh_check))
    assert ls_check['release'] == ls['release'] and lh_check['terrain'] == lh['terrain']
    assert ph['zero_fine_overlap_with_prior'] and ph['terrain'] == ph_check['terrain']
    assert ph_check['strict_local_receivers'] == ph_check['verified_dry_samples'] == ph['dry_samples']
    tf = NativeTransform.from_json(root / FRAME)
    sources = {name: pinned(record) for name, record in (('16/25', ls), ('43/32', lh), ('19/58–19/59', ph))}
    ls_path = signed(ls['vrt'], sources['16/25'])
    lh_path = signed(lh['terrain'], sources['43/32'])
    ph_path = signed(ph['terrain'], sources['19/58–19/59'])
    ls_relief = signed(ls['shaded'], sources['16/25'])
    ph_geometry, = (path for path in sources['19/58–19/59'] if path.endswith('/tile-geometry.json'))
    ls_shore = load_json(HERE.parent/'ls45/visual_r1/out/CHECK.json')['original_core_witness']
    lh_shore = lh_check['witnesses']['original_summit']
    peaks = (ls['summit_native'], lh['summit']['native_core_yx'])
    aprons = ((1558, 2411), (4143, 3093))
    rests = ((2033, 1420), (4678, 2910))
    report = dict(status='PASS', registry=registry, radius_m=int(RADIUS), hillshade_exaggeration=1,
        producers={key: rec['release']['manifest'] for key, rec in (('16/25', ls), ('43/32', lh), ('19/58–19/59', ph))},
        probes={
            '16/25': [point(tf, ls_path, peaks[0], expect=[ls['summit_effective_m'], np.nan]),
                      point(tf, ls_path, aprons[0]),
                      point(tf, ls_path, ls_shore['native_water_yx'], ls_shore['fine_water_rc'],
                            ls['subdivision'], [np.nan, 0.])],
            '43/32': [point(tf, lh_path, peaks[1], expect=[lh['summit']['effective_core_target_m'], np.nan]),
                      point(tf, lh_path, aprons[1]),
                      point(tf, lh_path, lh_shore['native_receiver_yx'], lh_shore['fine_receiver_rc'],
                            [45, 43], [np.nan, 0.])],
            '19/58–19/59': [point(tf, ph_path, row['native']) for row in ph_check['previews']]},
        bookmarks=[
            bookmark(tf, '16/25 mountain core', peaks[0], 28, 'Original stamp 106 and surrounding walls'),
            bookmark(tf, '16/25 signed mountain apron', aprons[0], 24, 'Signed D-111 apron and downhill terracing'),
            bookmark(tf, '16/25 receiving shore', rests[0], 15, 'Native 0 m coastal outlet'),
            bookmark(tf, '43/32 mountain core', peaks[1], 26, 'Stamp 233 and its lifted base'),
            bookmark(tf, '43/32 signed hill apron', aprons[1], 24, 'Signed hill country towards the rolling plain'),
            bookmark(tf, '43/32 receiving shore', rests[1], 15, 'Southwest outlet at 0 m')] +
            [bookmark(tf, title, row['native'], 22, 'Verified ordinary-only portion of the signed hill parcels')
             for title, row in zip(('19/58 ordinary hills', '19/59 ordinary hills', '19/59 rounded spill'),
                                   ph_check['previews'], strict=True)])
    tag = 'lp-production-review-807-ls45-lh37-ph37'
    with tempfile.TemporaryDirectory(dir=args.work) as directory:
        work = Path(directory)
        lh_dir = work / '43-32'
        ph_dir = work / '19-58-59'
        lh_dir.mkdir()
        ph_dir.mkdir()
        lh_files, lh_relief = relief_numeric(lh_path, lh['tile_geometry'], sources['43/32'],
            'tiles', f'terrain/production-review/{tag}/43-32', (0., 4700.), lh_dir)
        ph_files, ph_relief = relief_numeric(ph_path, ph_geometry, sources['19/58–19/59'],
            'tiles', f'terrain/production-review/{tag}/19-58-59', (0., 500.), ph_dir)
        assert lh_relief['cells'] == lh['dry_samples'] + lh['marine_stage_samples']
        assert lh_relief['tile_count'] == lh['tile_count']
        assert ph_relief['cells'] == ph['dry_samples'] and ph_relief['tile_count'] == ph_check['verified_tile_count']
        report['layers'] = {
            '16/25': dict(terrain=ls['vrt'], shade=ls['shaded'], shade_identity=file_identity(ls_relief)),
            '43/32': dict(terrain=lh['terrain'], shade=lh_relief['raster'], detail=lh_relief),
            '19/58–19/59': dict(terrain=ph['terrain'], shade=ph_relief['raster'], detail=ph_relief)}
        provenance = work / 'DISPLAY.json'
        for key, path in (('16/25', ls_relief),
                          ('43/32', lh_files[lh_relief['raster']][0]),
                          ('19/58–19/59', ph_files[ph_relief['raster']][0])):
            with rasterio.open(path) as src:
                assert geographic_crs_is_cearoi(src.crs)
                for proof in report['probes'][key]:
                    shade = next(src.sample([proof['geographic_xy']])).tolist()
                    assert len(shade) == 4 and shade[3] == 255 and max(shade[:3]) > 0
                    proof['expected_RGBA'] = shade
        write(provenance, report)
        retained = f'restart/production-review/{tag}/DISPLAY.json'
        assets = {**lh_files, **ph_files, retained: (provenance, file_identity(provenance))}
        policy = load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')
        release = publish(STORE, tag+'-display', assets, dict(registry=registry, display=retained), policy, work)
        for rec in report['layers'].values():
            with rasterio.open(STORE / rec['shade']) as src:
                assert src.count == 4
    write(args.out/'DISPLAY.json', dict(**report, tag=tag, release=release, installation=retained))


if __name__ == '__main__':
    dispatch(main)
