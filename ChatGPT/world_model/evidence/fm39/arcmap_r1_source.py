"""Export an ArcGIS map with the o893 coast bookmark and reopen both delivered assets."""
import argparse
from copy import deepcopy
import gc
import json
import os
from pathlib import Path
import sys
import tempfile
import traceback

import arcpy

from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'fb37'))
from arcgis import STORE, paired_samples

LABEL = 'LP-F2 o893 coast relief'
BOOKMARK = 'LP-F2 o893 branch and coast'
REGIONAL = 'Northern LP terrain and water stage (50 m)'


def connect(layer, path):
    layer['dataConnection'].update(dataset=path.name, workspaceConnectionString='DATABASE='+str(path.parent))


def export_review(project, work, original, raster, context, bounds):
    doc = load_json(original)
    layers = doc['layerDefinitions']
    numeric = next(layer for layer in layers if layer['name'] == REGIONAL)
    connect(numeric, raster)
    shade = deepcopy(layers[0])
    shade.update(name=LABEL, visibility=True, serviceLayerID=1+max(layer.get('serviceLayerID',0) for layer in layers))
    shade['uRI'] = shade['uRI'].rsplit('/', 1)[0] + '/LPF2o893_shade.json'
    connect(shade, context)
    layers.insert(2, shade)
    initial = doc['mapDefinition']
    initial['layers'].insert(2, shade['uRI'])
    requested = work/'input.mapx'
    requested.write_text(json.dumps(doc, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    current = project.importDocument(str(requested))
    assert not current.listBrokenDataSources()
    layout = project.createLayout(10, 8, 'INCH', 'Coast bookmark')
    frame = layout.createMapFrame(arcpy.Point(0,0), current, 'Coast')
    frame.elementWidth = 10
    frame.elementHeight = 8
    x0,y0,x1,y1 = bounds
    margin = 900.
    frame.camera.setExtent(arcpy.Extent(x0-margin,y0-margin,x1+margin,y1+margin, spatial_reference=current.spatialReference))
    frame.createBookmark(BOOKMARK, 'Native 50 m terrain, offshore continuation and signed o893 branch')
    current.exportToMAPX(str(work/'arcgis-export.mapx'))
    out = load_json(work/'arcgis-export.mapx')
    for key in ('defaultCamera', 'defaultExtent'):
        out['mapDefinition'][key] = initial[key]
    connections = {layer['name']: layer.get('dataConnection') or layer['featureTable']['dataConnection']
        for layer in doc['layerDefinitions']}
    for layer in out['layerDefinitions']:
        connection = layer.get('dataConnection') or layer['featureTable']['dataConnection']
        connection.update(connections[layer['name']])
    delivered = work/'LP Northern Fjords.mapx'
    delivered.write_text(json.dumps(out, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    return delivered, exported_frame_check(project, delivered, bounds)


def exported_frame_check(project, target, bounds):
    imported = project.importDocument(str(target))
    assert not imported.listBrokenDataSources()
    menu = [item.name for item in imported.listLayers() if item.visible]
    assert imported.listLayers()[0].name == 'Refined shaded relief (v5)'
    assert {LABEL, 'Northern LP coast', 'Northern shelf', 'Southeastern shelf'} <= set(menu)
    assert LABEL == imported.listLayers(LABEL)[0].name
    bookmark, = imported.listBookmarks(BOOKMARK)
    layout = project.createLayout(10, 8, 'INCH', 'Bookmark readback')
    frame = layout.createMapFrame(arcpy.Point(0,0), imported, 'Coast')
    frame.elementWidth = 10
    frame.elementHeight = 8
    frame.zoomToBookmark(bookmark)
    extent = frame.camera.getExtent()
    window = [extent.XMin,extent.YMin,extent.XMax,extent.YMax]
    assert all(window[i] <= bounds[i] for i in (0,1)) and all(window[i] >= bounds[i] for i in (2,3)), (window,bounds)
    result = dict(visible_layers=menu, default_camera=[imported.defaultCamera.X, imported.defaultCamera.Y],
        bookmark=bookmark.name, bookmark_bounds_m=window, broken_sources=0,
        paths={name: imported.listLayers(name)[0].dataSource for name in (REGIONAL,LABEL)})
    del frame, layout, bookmark, imported
    return result


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    plan = load_json(HERE/'INPUTS.json')
    proof_file = next(HERE.glob('assemble_r*/out/ASSEMBLY.json'))
    record = load_json(proof_file)
    assert record['status'] == 'PASS' and record['registry'] == declared.record()['registry_sha256']
    assert record['squares'] == plan['expected_checked_squares'] and record['regional_release'] == plan['regional_release']
    manifest = load_json(STORE/record['release'])
    view, shade = STORE/record['polar_vrt'], STORE/record['relief']
    for path in (view, shade):
        assert file_identity(path) == manifest['files'][path.relative_to(STORE).as_posix()]
    old = load_json(HERE/plan['previous_ArcGIS'])
    old_map = Path(old['map_file'])
    assert file_identity(old_map) == old['map_identity']
    approved = load_json(HERE/plan['approved_default_relief'])
    assert approved['camera_xy_m'] == old['camera_xy_m']
    canvas = arcpy.Raster(str(view))
    rgb = arcpy.Raster(str(shade))
    assert canvas.bandCount == 2 and canvas.meanCellWidth == canvas.meanCellHeight == 50.
    assert canvas.spatialReference.name == record['projection_display_name']
    assert rgb.bandCount == 3 and rgb.width == rgb.height == 384 and rgb.meanCellWidth == 50.
    coast = STORE/record['coast_terrain']
    points = paired_samples(view, coast, record['ArcGIS_coast_probes'])
    assert len(points) == 14 and all(item['terrain_and_stage_m'][1] == 0. and item['terrain_and_stage_m'][0] < 0. for item in points[:11])
    assert all(item['terrain_and_stage_m'][1] is None and item['terrain_and_stage_m'][0] > 0. for item in points[11:])
    exact = dict(F3=paired_samples(view, Path(record['exact_F3']), [(110,170),(220,260),(330,350)]),
        valley_795=paired_samples(view, STORE/record['valley_795'], [(66,200),(190,50),(287,319)]),
        trunk_763=paired_samples(view, STORE/record['trunk_763'], [(80,240),(160,160),(240,80)]))
    blank = Path(arcpy.GetInstallInfo()['InstallDir'])/'Resources/ArcToolBox/Services/routingservices/data/Blank.aprx'
    with tempfile.TemporaryDirectory(dir=args.work, ignore_cleanup_errors=True) as temp:
        work = Path(temp)
        temp_copy = work/'review.aprx'
        arcpy.mp.ArcGISProject(str(blank)).saveACopy(str(temp_copy))
        project = arcpy.mp.ArcGISProject(str(temp_copy))
        staged, checked = export_review(project, work, old_map, view, shade, record['coast_bounds'])
        assert checked['default_camera'] == old['camera_xy_m']
        assert Path(checked['paths'][REGIONAL]) == view and Path(checked['paths'][LABEL]) == shade
        target = (view.relative_to(STORE).parent/staged.name).as_posix()
        tag = view.parent.name
        index = f'restart/fjords/v6/{tag}/ArcGIS.json'
        report = dict(status='PASS', registry=record['registry'], ArcGIS_pro=arcpy.GetInstallInfo()['Version'],
            squares=record['squares'], map_file=target, map_identity=file_identity(staged), source=record['polar_vrt'],
            relief=record['relief'], pitch_m=canvas.meanCellWidth, bands=canvas.bandCount, coast_native_cells=points,
            fixed_controls=exact, **checked)
        journal = work/'ArcGIS.json'
        journal.write_text(json.dumps(report,indent=2)+'\n', encoding='utf-8')
        receipt = publish(STORE, tag+'-arcgis', {target:(staged,file_identity(staged)), index:(journal,file_identity(journal))},
            dict(registry=record['registry'], assembly=record['release'], arcgis_readback=index),
            load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json'), work)
        assert file_identity(STORE/target) == report['map_identity']
        assert exported_frame_check(project, STORE/target, record['coast_bounds']) == checked
        (args.out/'ARCGIS.json').write_text(json.dumps(dict(**report, installation=index, release=receipt['manifest']),indent=2)+'\n',
            encoding='utf-8')
        del project, canvas, rgb
        gc.collect()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for arg in ('root','work','out'):
        parser.add_argument('--'+arg,type=Path,required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    args.work.mkdir(parents=True, exist_ok=True)
    try:
        main(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
