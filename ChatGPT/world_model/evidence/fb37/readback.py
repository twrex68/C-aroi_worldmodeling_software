"""Reopen the immutable fjord map and test its native data independently of publication."""
import argparse
import gc
import json
import os
from pathlib import Path
import tempfile
import traceback

import arcpy

from arcgis import HERE, STORE, get_cell
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


def check_map(path, expected, work):
    blank = Path(arcpy.GetInstallInfo()['InstallDir']) / 'Resources/ArcToolBox/Services/routingservices/data/Blank.aprx'
    with tempfile.TemporaryDirectory(dir=work, ignore_cleanup_errors=True) as scratch:
        temp_project = Path(scratch) / 'review.aprx'
        arcpy.mp.ArcGISProject(str(blank)).saveACopy(str(temp_project))
        project = arcpy.mp.ArcGISProject(str(temp_project))
        imported = project.importDocument(str(path))
        assert not imported.listBrokenDataSources()
        visible = [layer.name for layer in imported.listLayers() if layer.visible]
        assert visible == expected['default_visible']
        first = imported.listLayers()[0]
        assert first.name == 'Refined shaded relief (v5)' and first.visible
        terrain = imported.listLayers('Northern LP terrain and water stage (50 m)')[0]
        assert Path(terrain.dataSource) == STORE / expected['source']
        camera = [imported.defaultCamera.X, imported.defaultCamera.Y]
        assert camera == expected['camera_xy_m']
        del first, terrain, imported, project
        gc.collect()
    return visible, camera


def main(args):
    declared.require_inside('lp', [0, 0, 7572, 8192], root=Path(os.environ['CEAROI_ROOT']))
    published = load_json(HERE / 'arcgis_r2/out/ARCGIS.json')
    release = load_json(STORE / published['release'])
    assert release['summary']['registry'] == declared.record()['registry_sha256']
    assert file_identity(STORE / published['installation']) == release['files'][published['installation']]
    expected = load_json(STORE / published['installation'])
    map_path = STORE / expected['map_file']
    ident = file_identity(map_path)
    assert ident == expected['map_identity'] == release['files'][expected['map_file']]
    terrain = STORE / expected['source']
    terrain_identity = file_identity(terrain)
    source_release = load_json(STORE / release['summary']['source_release'])
    assert terrain_identity == expected['source_identity'] == source_release['files'][expected['source']]
    ds = arcpy.Raster(str(terrain))
    ref = ds.spatialReference
    assert ds.bandCount == 2 and ds.meanCellWidth == ds.meanCellHeight == 50.
    assert ref.name == expected['spatial_reference'] and ref.projectionName == expected['projection']
    samples = {}
    for group, probes in expected['samples'].items():
        for probe in probes:
            actual = [get_cell(terrain, probe['xy_m'], band) for band in (1, 2)]
            assert actual == probe['terrain_and_stage_m'], (group, probe, actual)
        samples[group] = len(probes)
    visible, camera = check_map(map_path, expected, args.work)
    report = dict(status='PASS', version=arcpy.GetInstallInfo()['Version'], map_file=str(map_path),
        map_identity=ident, source=str(terrain), source_identity=terrain_identity, registry=release['summary']['registry'],
        sample_counts=samples, bands=ds.bandCount, pitch_m=ds.meanCellWidth, projection=ref.name,
        checked_squares=expected['checked_squares'], broken_sources=0, default_visible=visible, camera_xy_m=camera)
    (args.out / 'READBACK.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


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
        (args.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
