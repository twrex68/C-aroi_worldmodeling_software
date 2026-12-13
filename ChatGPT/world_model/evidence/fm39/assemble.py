"""Pin the checked regional source and add the verified o893 terrain without covering any gaps."""
import os
from pathlib import Path
import sys
import tempfile
import xml.etree.ElementTree as ET

import numpy as np
import rasterio
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'fb37'))
from mosaic import (APPROVED, FRAME, NO, POLICY, STORE, NativeTransform, declared, dispatch,
                    file_identity, load_json, publish, readback, save, signed, window)
from shelf_layers import add, place


def relief(path, merged, tile):
    """Paint the actual wet bed and dry wall on the native grid using the approved F3 palette."""
    data = merged.read(window=window(merged, tile.bounds))
    z, stage = data
    known = z != NO
    rgb = np.zeros((*z.shape, 3), dtype='uint8')
    dry = known & (stage == NO)
    wet = known & (stage != NO)
    for mask, heights, stops, colors in (
        (dry, z, [0,80,200,330,500,675,900], [[190,188,154],[169,170,138],[146,153,125],
            [143,143,124],[160,154,138],[187,179,160],[218,211,191]]),
        (wet, -z, [0,10,30,55,80,105,130], [[177,215,202],[133,196,191],[89,164,174],
            [58,133,153],[39,106,132],[28,83,114],[21,65,94]]),
    ):
        filled = z[tuple(ndimage.distance_transform_edt(~mask, return_distances=False, return_indices=True))]
        dy, dx = np.gradient(filled, 50., 50.)
        light = (.42*dx + .57*dy + .70) / np.sqrt(1. + dx*dx + dy*dy)
        brightness = np.clip(1 + .64*(light-.70), .58, 1.27)
        rgb[mask] = np.clip(np.column_stack([np.interp(heights[mask], stops, col)
            for col in np.asarray(colors).T])*brightness[mask, None], 0, 255).astype('uint8')
    with rasterio.Env(GDAL_TIFF_INTERNAL_MASK=True):
        with rasterio.open(path, 'w', driver='GTiff', width=tile.width, height=tile.height, count=3, dtype='uint8',
                compress='deflate', predictor=2, photometric='RGB', crs=tile.crs, transform=tile.transform) as output:
            output.write(np.moveaxis(rgb, -1, 0))
            output.write_mask(known.astype('uint8')*255)
    with rasterio.open(path) as read:
        np.testing.assert_array_equal(read.read(), np.moveaxis(rgb, -1, 0))
        np.testing.assert_array_equal(read.dataset_mask() != 0, known)
    return dict(dry_context=int(dry.sum()), wet_context=int(wet.sum()), unresolved_context=int((~known).sum()))


def paired_proxy(path, tile_path, tile):
    root = ET.Element('VRTDataset', rasterXSize=str(tile.width), rasterYSize=str(tile.height))
    ET.SubElement(root,'SRS').text = tile.crs.to_wkt()
    ET.SubElement(root,'GeoTransform').text = ','.join(map(str, tile.transform.to_gdal()))
    for i in (1, 2):
        band = ET.SubElement(root, 'VRTRasterBand', dataType='Float32', band=str(i))
        add(band, tile_path, i, tile.width, tile.height, 0, 0)
    mask = ET.SubElement(ET.SubElement(root, 'MaskBand'), 'VRTRasterBand', dataType='Byte')
    add(mask, tile_path, 'mask,1', tile.width, tile.height, 0, 0)
    ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)


def main(args):
    region_root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0,0,7572,8192], root=region_root)
    registry = declared.record()['registry_sha256']
    plan = load_json(HERE/'INPUTS.json')
    current = load_json(HERE/plan['verified_snapshot'])
    assert current['status'] == 'PASS' and current['all_tiles_verified'] and current['reference_verified']
    assert current['plots'] == plan['expected_checked_squares'] and current['release'] == plan['regional_release']
    assert current['plates'] == [1,2,3,4,5] and current['registry'] == registry
    for name in ('vrt', 'queue'):
        signed(current[name], current['release'])
    queue = load_json(STORE/current['queue'])
    assert len(queue['completed']) == current['plots']
    old = load_json(HERE.parent/'fb37/mosaic_r2/out/MOSAIC.json')
    signed(old['polar_vrt'], old['release'])
    signed(old['proxy'], old['release'])
    reference = load_json(APPROVED)
    approved = Path(reference['terrain'])
    signed(approved.relative_to(STORE).as_posix(), reference['manifest'])
    sea = old['shelf_sources']['shelves']
    for s in sea:
        signed(s, old['shelf_sources']['release'])
    contact = next(rec for rec in queue['completed'] if rec['tile'] == [81,50])
    assert signed(contact['terrain'], contact['release']) == contact['identity']
    assert contact['terrain'] == old['trunk_763']
    source = load_json(HERE/plan['o893_source'])
    checked = load_json(HERE/plan['o893_independently_verified'])
    assert checked['status'] == source['status'] == 'PASS' and checked['source_release'] == source['release']
    assert checked['registry'] == source['registry'] == registry
    declared.require_inside('lp', source['native_bounds'], root=region_root)
    coast_path = source['files']['800']['terrain']
    ident = signed(coast_path, source['release'])
    previous = load_json(STORE/old['base_queue'])
    prior = {tuple(rec['tile']): rec['identity'] for rec in previous['completed']}
    changed = [rec for rec in queue['completed'] if prior.get(tuple(rec['tile'])) != rec['identity']]
    assert changed
    region_xml = ET.parse(STORE/old['proxy'])
    nodes = region_xml.findall('.//SourceFilename')
    assert len(nodes) == 3
    for node in nodes:
        assert Path(node.text) == STORE/old['base_vrt']
        node.text = str((STORE/current['vrt']).resolve())
    tag = 'northern-712-o893-'+ident['sha256'][:12]
    destination = f'terrain/fjords/v6/{tag}'
    assets = dict(polar_vrt=f'{destination}/LP-northern-fjords-50m.vrt', regional_proxy=f'{destination}/regional-mask.vrt',
        coast_proxy=f'{destination}/o893-mask.vrt', relief=f'{destination}/LP-F2-o893-shaded-relief.tif',
        projection=f'{destination}/Cearoi-LP-northern-Lambert.prj', installation=f'restart/fjords/v6/{tag}/installation.json')

    with tempfile.TemporaryDirectory(dir=args.work) as tmp, rasterio.open(STORE/coast_path) as tile:
        work = Path(tmp)
        regional, composite, masked = work/'regional-mask.vrt', work/'view.vrt', work/'o893-mask.vrt'
        region_xml.write(regional, encoding='utf-8', xml_declaration=True)
        paired_proxy(masked, STORE/coast_path, tile)
        view = ET.parse(STORE/old['polar_vrt'])
        regional_refs = [n for n in view.findall('.//SourceFilename') if Path(n.text) == STORE/old['proxy']]
        assert len(regional_refs) == 2
        for n in regional_refs:
            n.text = str(regional)
        backdrop = work/'backdrop.vrt'
        view.write(backdrop, encoding='utf-8', xml_declaration=True)
        coast_refs = []
        with rasterio.open(backdrop) as base:
            for i, band in enumerate(view.findall('VRTRasterBand'), 1):
                source_node = len(band.findall('ComplexSource'))
                place(band,masked,tile,i,base.transform,('UseMaskBand','true'))
                coast_refs.append(band.findall('ComplexSource')[source_node].find('SourceFilename'))
            view.write(composite, encoding='utf-8', xml_declaration=True)
            with rasterio.open(composite) as merged:
                tile_window = window(merged,tile.bounds)
                z = tile.read()
                valid = z[0] != NO
                earlier, actual = base.read(window=tile_window), merged.read(window=tile_window)
                np.testing.assert_array_equal(actual[:, valid], z[:, valid])
                np.testing.assert_array_equal(actual[:, ~valid], earlier[:, ~valid])
                assert int(valid.sum()) == checked['checks']['800']['valid_elevations'] == 146663
                yy, xx = np.array(source['cells_missing_in_expanded_predecessor']).T
                np.testing.assert_array_equal(actual[1, yy, xx], 0.)
                assert np.all(actual[0, yy, xx] < 0.)
                shade = work/'shade.tif'
                colors = relief(shade, merged, tile)
                dry_probes = np.argwhere(valid & (z[1] == NO) & (z[0] > 75))
                dry_probes = dry_probes[[len(dry_probes)//4, len(dry_probes)//2, len(dry_probes)*3//4]]
                probes = np.vstack((np.column_stack((yy,xx)), dry_probes)).tolist()
        bounds = list(tile.bounds)
        for rec in changed:
            x1,y1,x2,y2 = rec['bounds']
            assert x2 <= bounds[0] or x1 >= bounds[2] or y2 <= bounds[1] or y1 >= bounds[3]
        tf = NativeTransform.from_json(region_root/FRAME)
        proof = readback(composite, current, approved, old['valley_795'], contact['terrain'], sea, tf, changed)
        for node in regional_refs:
            node.text = str(STORE/assets['regional_proxy'])
        for node in coast_refs:
            node.text = str(STORE/assets['coast_proxy'])
        view.write(composite, encoding='utf-8', xml_declaration=True)
        projection = work/'projection.prj'
        projection.write_text(view.find('SRS').text, encoding='utf-8')
        national = dict(status='PASS', registry=registry, squares=current['plots'], plates=current['plates'],
            regional_release=current['release'], regional_vrt=current['vrt'], queue=current['queue'],
            coast_terrain=coast_path, coast_source=source['release'], coast_source_identity=ident,
            coast_cells=int(valid.sum()), unbuilt_cells_passed_through=int((~valid).sum()),
            coast_bounds=bounds, context=colors, ArcGIS_coast_probes=probes,
            valley_795=old['valley_795'], trunk_763=old['trunk_763'], exact_F3=str(approved),
            projection_display_name=old['projection_display_name'], controls=proof, **assets)
        journal = work/'installation.json'
        save(journal,national)
        payload = {assets[key]:(path,file_identity(path)) for key,path in
            [('polar_vrt',composite),('regional_proxy',regional),('coast_proxy',masked),
                ('relief',shade),('projection',projection),('installation',journal)]}
        release = publish(STORE, tag, payload, dict(registry=registry, installation=assets['installation'],
            regional=current['release'], local_repair=source['release']), load_json(POLICY), work)
        for name, (_,digest) in payload.items():
            assert file_identity(STORE/name) == digest
        with rasterio.open(STORE/assets['polar_vrt']) as final:
            final_data = final.read(window=window(final,tile.bounds))
            np.testing.assert_array_equal(final_data, actual)
        save(args.out/'ASSEMBLY.json', dict(**national, release=release['manifest']))


if __name__ == '__main__':
    dispatch(main)
