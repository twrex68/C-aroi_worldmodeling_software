"""Read the delivered two-band mosaic in ArcGIS Pro and retain the reviewed F3 map view."""
import argparse
import gc
import json
import os
from pathlib import Path
import tempfile
import traceback

import arcpy

from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
STORE = Path('F:/LP-terrain')


def get_cell(path, xy, band):
    value = str(arcpy.management.GetCellValue(str(path), f'{xy[0]:.3f} {xy[1]:.3f}', str(band))[0]).strip()
    if value.lower() in ('nodata', 'no_data', 'nan') or value.startswith('-9999'):
        return None
    return float(value.replace(',', '.'))


def paired_samples(mosaic, source, centres):
    raster = arcpy.Raster(str(source))
    results = []
    for row, col in centres:
        xy = [raster.extent.XMin+50.*(col+.5), raster.extent.YMax-50.*(row+.5)]
        expected = [get_cell(source, xy, band) for band in (1, 2)]
        actual = [get_cell(mosaic, xy, band) for band in (1, 2)]
        assert actual == expected, (str(source), xy, expected, actual)
        results.append(dict(xy_m=xy, terrain_and_stage_m=actual))
    return results


def main(args):
    declared.require_inside('lp', [0, 0, 7572, 8192], root=Path(os.environ['CEAROI_ROOT']))
    info = load_json(HERE / 'mosaic_r2/out/MOSAIC.json')
    assert declared.record()['registry_sha256'] == info['registry']
    mosaic = STORE / info['polar_vrt']
    digest = file_identity(mosaic)
    assert digest == load_json(STORE / info['release'])['files'][info['polar_vrt']]
    raster = arcpy.Raster(str(mosaic))
    assert raster.bandCount == 2 and (raster.meanCellWidth, raster.meanCellHeight) == (50., 50.)
    ref = raster.spatialReference
    assert ref.name == info['projection_display_name'] and ref.type == 'Projected'
    proof = dict(
        F3=paired_samples(mosaic, Path(info['exact_F3']), [(110, 170), (220, 260), (330, 350)]),
        valley_795=paired_samples(mosaic, STORE / info['valley_795'], [(66, 200), (190, 50), (287, 319)]),
        trunk_763=paired_samples(mosaic, STORE / info['trunk_763'], [(80, 240), (160, 160), (240, 80)]))
    queue = load_json(STORE / info['base_queue'])
    previous = load_json(STORE / info['previous_view_release'])
    old_install = load_json(STORE / previous['summary']['installation'])
    old_queue = load_json(STORE / old_install['geographic_readback']['base_queue'])
    old_keys = {tuple(item['tile']) for item in old_queue['completed']}
    ordinary = [item for item in queue['completed'] if tuple(item['tile']) not in old_keys and item['remaining_unbuilt'] == 0]
    proof['recent_ordinary_square'] = []
    for plate in (1, 2, 3, 4, 5):
        entry = next(item for item in ordinary if item['plate'] == plate)
        result, = paired_samples(mosaic, STORE / entry['terrain'], [(160, 160)])
        assert result['terrain_and_stage_m'][0] is not None
        proof['recent_ordinary_square'].append(dict(plate=plate, tile=entry['tile'], **result))

    approved = load_json(HERE.parent / 'fv32/viewmap_r1/out/MAP.json')
    template = Path(approved['map_file'])
    assert file_identity(template) == approved['file']
    map_doc = load_json(template)
    map_doc['mapDefinition']['name'] = 'Northern LP fjords'
    layer = next(item for item in map_doc['layerDefinitions'] if item['name'] == 'Fork elevation and stage')
    layer['name'] = 'Northern LP terrain and water stage (50 m)'
    layer['dataConnection']['dataset'] = mosaic.name
    layer['dataConnection']['workspaceConnectionString'] = 'DATABASE=' + str(mosaic.parent)
    blank = Path(arcpy.GetInstallInfo()['InstallDir']) / 'Resources/ArcToolBox/Services/routingservices/data/Blank.aprx'
    with tempfile.TemporaryDirectory(dir=args.work, ignore_cleanup_errors=True) as tmp:
        work = Path(tmp)
        project_copy = work / 'review.aprx'
        arcpy.mp.ArcGISProject(str(blank)).saveACopy(str(project_copy))
        project_doc = arcpy.mp.ArcGISProject(str(project_copy))
        view = work / 'LP Northern Fjords.mapx'
        view.write_text(json.dumps(map_doc, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        checked = project_doc.importDocument(str(view))
        layers = checked.listLayers()
        assert not checked.listBrokenDataSources()
        assert [item.name for item in layers if item.visible] == approved['default_visible']
        assert layers[0].name == approved['default_relief_layers'][0] and layers[0].visible
        assert {'Northern LP coast', 'Northern shelf', 'Southeastern shelf'} <= {item.name for item in layers if item.visible}
        numeric = next(item for item in layers if item.name == layer['name'])
        assert Path(numeric.dataSource) == mosaic
        camera = [checked.defaultCamera.X, checked.defaultCamera.Y]
        assert camera == approved['camera_xy_m']
        map_name = (Path(info['polar_vrt']).parent / view.name).as_posix()
        identity = file_identity(view)
        report = dict(status='PASS', version=arcpy.GetInstallInfo()['Version'], source=info['polar_vrt'], source_identity=digest,
            bands=raster.bandCount, pitch_m=[raster.meanCellWidth, raster.meanCellHeight],
            spatial_reference=ref.name, projection=ref.projectionName, linear_unit=ref.linearUnitName, samples=proof,
            map_file=map_name, map_identity=identity, default_visible=approved['default_visible'], camera_xy_m=camera,
            approved_template=approved['file'], checked_squares=info['ordinary_squares'])
        tag = mosaic.parent.name
        journal = work / 'arcgis.json'
        journal.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
        index = f'restart/fjords/v6/{tag}/arcgis.json'
        release = publish(STORE, f'cearoi-arcgis-map-{tag}',
            {map_name: (view, identity), index: (journal, file_identity(journal))},
            dict(registry=info['registry'], source_release=info['release'], arcgis_readback=index),
            load_json(HERE.parent / 'rg28/EXTERNAL_RETENTION.json'), work)
        assert file_identity(STORE / map_name) == identity
        delivered = project_doc.importDocument(str(STORE / map_name))
        assert not delivered.listBrokenDataSources()
        assert [item.name for item in delivered.listLayers() if item.visible] == approved['default_visible']
        args.out.joinpath('ARCGIS.json').write_text(json.dumps(dict(**report, installation=index, release=release['manifest']), indent=2)+'\n', encoding='utf-8')
        del delivered, checked, numeric, layers, project_doc
        gc.collect()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('root', 'work', 'out'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    args.work.mkdir(parents=True, exist_ok=True)
    try:
        main(args)
    except Exception:
        args.out.joinpath('FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
