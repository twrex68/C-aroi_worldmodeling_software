"""Compose and reopen the LP map in ArcGIS, with independent Cëaroi map-point checks."""
import argparse
from copy import deepcopy
import gc
import json
import math
import os
from pathlib import Path
import re
import tempfile
import traceback

import arcpy
from PIL import Image, ImageStat

from world_model.evidence.fm41.arcmap import STORE, REGIONAL, connect, extent, get_cell
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent


def write(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)+'\n', encoding='utf-8')


def checked(owner):
    assert owner['exit_code'] == owner['accounting']['active_processes'] == 0


def signed(path, manifest):
    asset = STORE / path
    assert file_identity(asset) == load_json(STORE / manifest)['files'][path]
    return asset


def cearoi_reference(ref, radius):
    wkt = ref.exportToString()
    sphere = re.search(r'SPHEROID\["[^"]+",(\d+(?:\.\d*)?),(\d+(?:\.\d*)?)\]', wkt)
    assert sphere and float(sphere[1]) == radius and float(sphere[2]) == 0., wkt
    return ref


def transform(xy, source, target):
    pos = arcpy.PointGeometry(arcpy.Point(*xy), source).projectAs(target).firstPoint
    assert pos and math.isfinite(pos.X) and math.isfinite(pos.Y), (xy, source.name, target.name)
    return [pos.X, pos.Y]


def native_get(path, xy, band):
    result = str(arcpy.management.GetCellValue(str(path), f'{xy[0]:.14f} {xy[1]:.14f}', str(band))[0]).strip()
    if result.lower() in ('nodata', 'no_data', 'nan'):
        return None
    return float(result.replace(',', '.'))


def prior_probes(parent):
    def note(round_id):
        return load_json(HERE.parent / round_id / 'arcmap_r1/out/ARCGIS.json')
    a, b, c, d = (note(phase) for phase in ('fm39', 'fm41', 'fm42', 'fm43'))
    results = [
        *a['coast_native_cells'], *(row for group in a['fixed_controls'].values() for row in group),
        *(row for group in b['new_coast_probes'].values() for row in group), b['o881_selected_dry_cell'],
        *c['new_o2450_probes'], *c['new_ordinary_probes'].values(), *d['new_o57_probes'],
        *(row for group in parent['branch_probes'].values() for row in group),
        *parent['additional_ordinary_probes'].values()]
    assert len(results) == 100
    return results


def assets(display):
    return {key: {
        'shade': signed(row['shade'], display['producers'][key] if key == '16/25' else display['release']['manifest']),
        'terrain': signed(row['terrain'], display['producers'][key])}
        for key, row in display['layers'].items()}


def layers_for(lanes):
    return {name: (f'{name} shaded terrain', f'{name} elevation and fixed water (50 m)') for name in lanes}


def add_layers(model, lanes):
    numeric = next(q for q in model['layerDefinitions'] if q['name'] == REGIONAL)
    relief = model['layerDefinitions'][0]
    layers = model['layerDefinitions']
    ids = model['mapDefinition']['layers']
    scope = layers_for(lanes)
    insert = 2
    for index, (key, types) in enumerate(lanes.items()):
        shadename, terrainname = scope[key]
        for style, template, name in (('shade', relief, shadename), ('terrain', numeric, terrainname)):
            layer = deepcopy(template)
            layer.update(name=name, visibility=style == 'shade', expanded=False,
                         description='Signed terrain source and matching review relief',
                         serviceLayerID=max(q.get('serviceLayerID', 0) for q in layers)+1)
            layer['uRI'] = layer['uRI'].rsplit('/', 1)[0] + f'/production_review_{index}_{style}.json'
            connect(layer, types[style])
            color = layer['colorizer']
            if style == 'shade':
                color.update(alphaBandIndex=3, useDefaultMapping=False, useGammaStretch=False,
                             useRedBand=True, useGreenBand=True, useBlueBand=True)
                for token in ('stretchStatsRed', 'stretchStatsGreen', 'stretchStatsBlue'):
                    color.pop(token, None)
            else:
                cap = {'16/25': 3800., '43/32': 4700., '19/58–19/59': 600.}[key]
                stats = color['stretchStats']
                stats.update(min=0., max=cap, mean=cap*.4, stddev=cap*.22,
                             limitMin=0., limitMax=cap)
                for attr in ('histogram', 'covariances', 'nsamples'):
                    stats.pop(attr, None)
            layer['autoComputeStatsHistogram'] = False
            layers.insert(insert, layer)
            ids.insert(insert, layer['uRI'])
            insert += 1


def create_document(project, work, original, lanes, display):
    model = load_json(original)
    add_layers(model, lanes)
    model['mapDefinition']['name'] = 'LP production terrain review'
    source = work / 'input.mapx'
    write(source, model)
    current = project.importDocument(str(source))
    assert not current.listBrokenDataSources()
    sr = cearoi_reference(current.spatialReference, display['radius_m'])
    geo = cearoi_reference(arcpy.Raster(str(lanes['16/25']['terrain'])).spatialReference, display['radius_m'])
    layout = project.createLayout(10, 8, 'INCH', 'New native terrain bookmarks')
    frame = layout.createMapFrame(arcpy.Point(0, 0), current, 'Terrain')
    frame.elementWidth, frame.elementHeight = 10, 8
    for row in display['bookmarks']:
        q = [transform(xy, geo, sr) for xy in row['geographic_perimeter']]
        xs, ys = zip(*q, strict=True)
        actual = [min(xs), min(ys), max(xs), max(ys)]
        expected = row['expected_map_bounds']
        assert all(abs(a-b) < .02 for a,b in zip(actual, expected, strict=True)), (row['name'], actual, expected)
        frame.camera.setExtent(arcpy.Extent(*actual, spatial_reference=sr))
        frame.createBookmark(row['name'], row['detail'])
    exported = work / 'arcgis-export.mapx'
    current.exportToMAPX(str(exported))
    created = load_json(exported)['mapDefinition']['bookmarks']
    added = {row['name'] for row in display['bookmarks']}
    inserts = [bookmark for bookmark in created if bookmark['name'] in added]
    assert len(inserts) == len(added)
    model['mapDefinition']['bookmarks'].extend(inserts)
    result = work / 'LP Production Terrain Review.mapx'
    write(result, model)
    del frame, layout, current
    return result


def check_numeric(lanes, probes, sr, radius):
    results = {}
    for key, items in probes.items():
        data, shade = (lanes[key][name] for name in ('terrain','shade'))
        source_raster = arcpy.Raster(str(data))
        color_raster = arcpy.Raster(str(shade))
        geo = cearoi_reference(source_raster.spatialReference, radius)
        cearoi_reference(color_raster.spatialReference, radius)
        assert source_raster.bandCount == 2 and color_raster.bandCount == 4
        results[key] = []
        for proof in items:
            xy = proof['geographic_xy']
            xy_map = transform(xy, geo, sr)
            projection_error = math.dist(xy_map, proof['expected_map_xy'])
            assert projection_error < .015, (key, xy_map, proof['expected_map_xy'])
            restored = transform(xy_map, sr, geo)
            assert math.dist(restored, xy) < 1.e-9, (xy, restored)
            heights = [native_get(data, restored, b) for b in (1, 2)]
            for actual, expected in zip(heights, proof['expected_values'], strict=True):
                if expected is None:
                    assert actual is None, (key, proof, heights)
                else:
                    assert actual is not None and abs(actual-expected) < .0005, (key, proof, heights)
            color = [native_get(shade, restored, b) for b in (1, 2, 3, 4)]
            assert color == proof['expected_RGBA'], (key, proof, color)
            results[key].append(dict(**proof, map_xy_m=xy_map, arcgis_values=heights, arcgis_RGBA=color,
                                     independent_projection_error_m=projection_error))
        del source_raster, color_raster
    return results


def verify_map(project, document, reference, lanes, display, parent, previous, preview_dir=None):
    paper = load_json(document)
    template = load_json(reference)
    for token in ('defaultCamera', 'defaultExtent', 'spatialReference'):
        assert paper['mapDefinition'][token] == template['mapDefinition'][token]
    older = {layer['name']: layer for layer in template['layerDefinitions']}
    assert [layer for layer in paper['layerDefinitions'] if layer['name'] in older] == list(older.values())
    compare = paper['mapDefinition']['bookmarks'][:len(parent['bookmarks_m'])]
    assert compare == template['mapDefinition']['bookmarks']
    current = project.importDocument(str(document))
    assert not current.listBrokenDataSources()
    assert [current.defaultCamera.X, current.defaultCamera.Y] == parent['default_camera']
    assert current.listLayers()[0].name == 'Refined shaded relief (v5)' and current.listLayers()[0].visible
    scopes = layers_for(lanes)
    delivered_sources = {}
    for key, (shadename, terrainname) in scopes.items():
        shade, = current.listLayers(shadename)
        terrain, = current.listLayers(terrainname)
        assert shade.visible and not terrain.visible
        assert Path(shade.dataSource) == lanes[key]['shade']
        assert Path(terrain.dataSource) == lanes[key]['terrain']
        delivered_sources[key] = dict(shade=Path(shade.dataSource), terrain=Path(terrain.dataSource))
        del shade, terrain
    northern, = current.listLayers(REGIONAL)
    view = Path(northern.dataSource)
    assert view == STORE / parent['numeric_source']
    for row in previous:
        assert [get_cell(view, row['xy_m'], band) for band in (1, 2)] == row['terrain_and_stage_m']
    sr = cearoi_reference(current.spatialReference, display['radius_m'])
    probes = check_numeric(delivered_sources, display['probes'], sr, display['radius_m'])
    actual_bookmarks = {}
    renders = {}
    layout = project.createLayout(10, 8, 'INCH', 'Reopened terrain verification')
    frame = layout.createMapFrame(arcpy.Point(5, 4), current, 'Terrain')
    frame.elementWidth, frame.elementHeight = 10, 8
    expectation = {row['name']: row['expected_map_bounds'] for row in display['bookmarks']}
    assert len(current.listBookmarks()) == len(parent['bookmarks_m']) + len(expectation)
    for name, old in parent['bookmarks_m'].items():
        book, = current.listBookmarks(name)
        frame.zoomToBookmark(book)
        actual = extent(frame.camera.getExtent())
        assert actual == old, (name, actual, old)
        actual_bookmarks[name] = actual
    for name, bounds in expectation.items():
        book, = current.listBookmarks(name)
        frame.zoomToBookmark(book)
        actual = extent(frame.camera.getExtent())
        assert all(actual[i] <= bounds[i] + .02 for i in (0,1))
        assert all(actual[i] >= bounds[i] - .02 for i in (2,3))
        actual_bookmarks[name] = actual
        if preview_dir is not None and name in ('16/25 mountain core', '43/32 mountain core', '19/58 ordinary hills'):
            raster = preview_dir / (name.replace('/', '-')+'.png')
            layout.exportToPNG(str(raster), resolution=48)
            with Image.open(raster) as image:
                rgb = image.convert('RGB')
                deviation = ImageStat.Stat(rgb).stddev
                assert max(deviation) > 6. and len(rgb.getcolors(rgb.width*rgb.height)) > 30, name
                renders[name] = dict(width=rgb.width, height=rgb.height, color_sd=deviation)
    del frame
    del book, layout, northern, current
    return dict(bookmarks_m=actual_bookmarks, ArcGIS_pro=arcpy.GetInstallInfo()['Version'],
                exact_inherited_probes=len(previous), new_probes=probes, broken_sources=0,
                unchanged_F3_default_camera=parent['default_camera'], same_original_layers=len(older),
                render_checks=renders)


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=root)
    registry = declared.record()['registry_sha256']
    display_path = HERE/'prepare_r3/out/DISPLAY.json'
    display = load_json(display_path)
    checked(load_json(HERE/'prepare_r3_owner.result.json'))
    assert display['status'] == 'PASS' and display['registry'] == registry
    assert display['radius_m'] == 10512070
    source_note = HERE.parent/'fm44/arcmap_r1/out/ARCGIS.json'
    prior = load_json(source_note)
    checked(load_json(HERE.parent/'fm44/arcmap_r1_owner.result.json'))
    assert prior['status'] == 'PASS' and prior['squares'] == 807 and prior['broken_sources'] == 0
    original = signed(prior['map_file'], prior['release'])
    previous = prior_probes(prior)
    lanes = assets(display)
    blank = Path(arcpy.GetInstallInfo()['InstallDir'])/'Resources/ArcToolBox/Services/routingservices/data/Blank.aprx'
    with tempfile.TemporaryDirectory(dir=args.work, ignore_cleanup_errors=True) as tmp:
        work = Path(tmp)
        project_path = work / 'review.aprx'
        arcpy.mp.ArcGISProject(str(blank)).saveACopy(str(project_path))
        project = arcpy.mp.ArcGISProject(str(project_path))
        document = create_document(project, work, original, lanes, display)
        prepared = verify_map(project, document, original, lanes, display, prior, previous, preview_dir=work)
        tag = display['tag']
        target = f'terrain/production-review/{tag}/{document.name}'
        installation = f'restart/production-review/{tag}/ArcGIS.json'
        proof = work/'ArcGIS.json'
        report = dict(status='PASS', registry=registry, radius_m=display['radius_m'],
                      map_file=target, map_identity=file_identity(document),
                      northern_parent=prior['release'], numerical_fjord_source=prior['numeric_source'],
                      display_release=display['release']['manifest'], sources=display['layers'], **prepared)
        write(proof, report)
        manifest = publish(STORE, tag+'-arcgis',
                    {target: (document, file_identity(document)), installation: (proof, file_identity(proof))},
                    dict(registry=registry, map_file=target, readback=installation),
                    load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json'), work)
        assert file_identity(STORE/target) == report['map_identity']
        reopened = verify_map(project, STORE/target, original, lanes, display, prior, previous)
        assert {k: v for k, v in prepared.items() if k != 'render_checks'} == {
            k: v for k, v in reopened.items() if k != 'render_checks'}
        write(args.out/'ARCGIS.json', dict(**report, release=manifest, installation=installation))
        del project
        gc.collect()


if __name__ == '__main__':
    parse = argparse.ArgumentParser()
    for argument in ('root', 'out', 'work'):
        parse.add_argument('--'+argument, type=Path, required=True)
    args = parse.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    args.work.mkdir(parents=True, exist_ok=True)
    try:
        main(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
