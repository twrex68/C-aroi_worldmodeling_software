"""Compose the independently checked northern tiles with the signed contact and shelf layers."""
import os
from pathlib import Path
import sys
import tempfile
import xml.etree.ElementTree as ET

import numpy as np
import rasterio
from rasterio.windows import Window, from_bounds
from rasterio.warp import transform

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'fc35'))
from fjord_site import (APPROVED, FRAME, NO, POLICY, STORE, NativeTransform,
                        check, declared, dispatch, file_identity, load_json, project, publish, save)
from batches import verified_installation
from regional_support import CHARTS


def signed(path, release):
    ident = file_identity(STORE / path)
    assert ident == load_json(STORE / release)['files'][path], path
    return ident


def window(dst, bounds):
    return from_bounds(*bounds, dst.transform).round_offsets().round_lengths()


def exact_tile(dst, src):
    with rasterio.open(src) as tile:
        actual = dst.read(window=window(dst, tile.bounds))
        np.testing.assert_array_equal(actual, tile.read())
        return tile.width * tile.height


def readback(path, current, approved, valley, contact, shelves, tf, additions):
    with rasterio.open(path) as dst, rasterio.open(STORE / current['vrt']) as regional:
        assert dst.transform == regional.transform and dst.shape == regional.shape
        assert dst.crs == regional.crs and dst.count == 2 and dst.res == (50., 50.)
        controls = dict(approved_F3_cells=exact_tile(dst, approved),
                        specialist_763_cells=exact_tile(dst, STORE / contact),
                        replacement_795_cells=exact_tile(dst, STORE / valley))
        wet = check.signed_valley('lp-fjord-revised-795-dry-valley-v1', 'revised-795-dry-valley-50m.npz')
        pts = wet['inlet_grid_rc']
        values = np.array(list(dst.sample(np.column_stack([(pts[:, 1]+.5)*50., -(pts[:, 0]+.5)*50.]))))
        np.testing.assert_array_equal(values[:, 0], wet['inlet_bed_m'])
        np.testing.assert_array_equal(values[:, 1], wet['inlet_stage_m'])
        controls['exact_795_inlet_cells'] = len(pts)
        controls['R13_mouths'] = {}
        for mouth in (1, 2):
            meta = load_json(STORE / f'restart/fjords/r13-{mouth}/revised-grid.json')
            yy, xx, _ = project(*tf.latlon(*meta['face_native_yx']))
            r, c = dst.index(xx*50., -yy*50.)
            w = Window(c-60, r-60, 121, 121)
            query = dst.read(window=w)
            np.testing.assert_array_equal(query, regional.read(window=w))
            np.testing.assert_array_equal(query[:, 60, 60], [-170., 0.])
            controls['R13_mouths'][str(mouth)] = dict(sill_and_stage_m=query[:, 60, 60].tolist(),
                exact_context_cells=w.width*w.height)
        controls['shelves'] = {}
        for (receipt, native), warp in zip(CHARTS, shelves, strict=True):
            filled = present = 0
            with rasterio.open(STORE / native) as source, rasterio.open(STORE / warp) as chart:
                thumbnails = source.read(1, out_shape=(64, 64))
                valid = np.argwhere(thumbnails != source.nodata)
                assert len(valid) >= 19
                for index in np.linspace(0, len(valid)-1, 19, dtype=int):
                    row, col = valid[index]
                    x, y = source.xy(int((row+.5)*source.height/64), int((col+.5)*source.width/64))
                    xx, yy = transform(source.crs, dst.crs, [x], [y])
                    def neighbourhood(ds):
                        r, c = ds.index(xx[0], yy[0])
                        return ds.read([1, 2], window=Window(c-12, r-12, 25, 25), boundless=True, fill_value=NO)
                    before, expected, actual = map(neighbourhood, (regional, chart, dst))
                    known = before[0] != NO
                    added = ~known & (expected[0] != NO)
                    np.testing.assert_array_equal(actual[:, known], before[:, known])
                    np.testing.assert_array_equal(actual[:, added], expected[:, added])
                    assert np.all(actual[1, added] == 0.)
                    filled += int(added.sum())
                    present += int(known.sum())
            assert filled > 0, native
            controls['shelves'][receipt] = dict(shelf_bed_and_stage_cells=filled, regional_exact_cells=present)
        valid = 0
        with rasterio.open(STORE / valley) as replacement:
            valley_box = replacement.bounds
        for entry in additions:
            left, bottom, right, top = entry['bounds']
            assert right <= valley_box.left or left >= valley_box.right or top <= valley_box.bottom or bottom >= valley_box.top, entry['tile']
            w = window(dst, (left, bottom, right, top))
            expected = regional.read(window=w)
            supported = expected[0] != NO
            np.testing.assert_array_equal(dst.read(window=w)[:, supported], expected[:, supported])
            valid += int(supported.sum())
        controls.update(checked_added_or_revised_squares=len(additions), exact_added_or_revised_cells=valid)
    return controls


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=root)
    registry = declared.record()['registry_sha256']
    old = load_json(HERE.parent / 'fc35/name_r1/out/PUBLISHED.json')
    assert old['registry'] == registry
    signed(old['polar_vrt'], old['release'])
    signed(old['terrain'], old['numerical_release'])
    old_support = old['geographic_readback']['shelf_support']
    for item in (old_support['proxy'], *old_support['shelves']):
        signed(item, old_support['release'])
    current, queue = verified_installation(STORE, registry)
    assert current['all_tiles_verified'] and current['reference_verified']
    assert current['plots'] >= 640 and len(current['plates']) == 5
    contact = next(item for item in queue['completed'] if item['tile'] == [81, 50])
    assert contact['terrain'].startswith('terrain/fjords/v5/specialist-763-bd6896af4f87')
    assert signed(contact['terrain'], contact['release']) == contact['identity']
    reference = load_json(APPROVED)
    approved = Path(reference['terrain'])
    signed(approved.relative_to(STORE).as_posix(), reference['manifest'])
    former_queue = load_json(STORE / old['geographic_readback']['base_queue'])
    old_id = {tuple(item['tile']): item['identity'] for item in former_queue['completed']}
    changes = [item for item in queue['completed'] if old_id.get(tuple(item['tile'])) != item['identity']]
    assert changes
    proxy = ET.parse(STORE / old_support['proxy'])
    names = proxy.findall('.//SourceFilename')
    assert len(names) == 3
    for node in names:
        assert Path(node.text) == STORE / old['underlying_regional']
        node.text = str((STORE / current['vrt']).resolve())

    with tempfile.TemporaryDirectory(dir=args.work) as tmp:
        work = Path(tmp)
        overlay = work / 'regional-mask.vrt'
        proxy.write(overlay, encoding='utf-8', xml_declaration=True)
        old_view = ET.parse(STORE / old['polar_vrt'])
        locations = [node for node in old_view.findall('.//SourceFilename') if Path(node.text) == STORE / old_support['proxy']]
        assert len(locations) == 2
        for node in locations:
            node.text = str(overlay.resolve())
        view = work / 'northern.vrt'
        old_view.write(view, encoding='utf-8', xml_declaration=True)
        tf = NativeTransform.from_json(root / FRAME)
        proof = readback(view, current, approved, old['terrain'], contact['terrain'], old_support['shelves'], tf, changes)
        tag = Path(current['vrt']).parent.name
        folder = f'terrain/fjords/v6/checked-{tag}'
        result = dict(status='PASS', registry=registry, ordinary_squares=current['plots'], plates=current['plates'],
            remaining_ordinary_screen=current['remaining_ordinary_screen'],
            remaining_mixed_or_numerically_deferred=current['remaining_mixed_or_numerically_deferred'],
            base_vrt=current['vrt'], base_vrt_identity=file_identity(STORE / current['vrt']),
            base_queue=current['queue'], previous_view=old['polar_vrt'], previous_view_release=old['release'],
            polar_vrt=f'{folder}/LP-northern-fjords-50m.vrt', proxy=f'{folder}/regional-mask.vrt',
            projection=f'{folder}/Cearoi-LP-northern-Lambert.prj', projection_display_name=old['projection_display_name'],
            valley_795=old['terrain'], trunk_763=contact['terrain'], exact_F3=str(approved),
            shelf_sources=old_support, readback=proof)
        for node in locations:
            node.text = str((STORE / result['proxy']).resolve())
        old_view.write(view, encoding='utf-8', xml_declaration=True)
        prj = work / 'projection.prj'
        prj.write_text(old_view.find('SRS').text, encoding='utf-8')
        index = f'restart/fjords/v6/checked-{tag}/installation.json'
        journal = work / 'installation.json'
        save(journal, result)
        payload = {name: (asset, file_identity(asset)) for name, asset in
            ((result['polar_vrt'], view), (result['proxy'], overlay), (result['projection'], prj), (index, journal))}
        release = publish(STORE, f'cearoi-arcgis-checked-{tag}', payload,
            dict(registry=registry, base=current['vrt'], installation=index), load_json(POLICY), work)
        for name, (_, identity) in payload.items():
            assert file_identity(STORE / name) == identity
        with rasterio.open(STORE / result['polar_vrt']) as dst:
            exact_tile(dst, approved)
            exact_tile(dst, STORE / old['terrain'])
        save(args.out / 'MOSAIC.json', dict(**result, installation=index, release=release['manifest']))


if __name__ == '__main__':
    dispatch(main)
