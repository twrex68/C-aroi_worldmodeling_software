"""Reopen the five eastern routing checks in their actual LP coastal setting."""
import hashlib
import json
import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import arcpy

from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EV = HERE.parent
LAND = 'LP eastern drainage joins in context'
REFERENCE = 'Authored coast and checked drainage strip'


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=root)
    context_path = max(HERE.glob('display_r*/out/CONTEXT.json'), key=lambda p: int(p.parents[1].name.split('_r')[-1]))
    context = load_json(context_path)
    rows = context['rows']
    assert len(rows) == len({r['site'] for r in rows}) == 5
    source = load_json(EV/'rg35/eastdisplay_r1/out/DISPLAY.json')
    store = Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    tag = hashlib.sha256((file_identity(context_path)['sha256'] + file_identity(Path(__file__))['sha256']).encode()).hexdigest()[:12]
    destination = root/'LP-review-data'/'ArcGIS'/('LP-eastern-drainage-'+tag)
    destination.mkdir(parents=True, exist_ok=True)
    expected = {}
    by_name = {}
    initial = next(r for r in rows if r['block'] == '41/75')
    for row in rows:
        local = context_path.parent/row['file']
        path = destination/local.name
        if not path.exists():
            shutil.copyfile(local, path)
        assert file_identity(path) == file_identity(local)
        row['path'] = path

    default = Path(arcpy.GetInstallInfo()['InstallDir'])/'Resources/ArcToolBox/Services/routingservices/data/Blank.aprx'
    map_file = destination/(LAND+'.mapx')
    preview = destination/'41-75 coast and drainage strip.png'
    with TemporaryDirectory(dir=args.work, ignore_cleanup_errors=True) as temp:
        work = Path(temp)
        project = arcpy.mp.ArcGISProject(str(default))
        project.saveACopy(str(work/'joins.aprx'))
        del project
        project = arcpy.mp.ArcGISProject(str(work/'joins.aprx'))
        m = project.createMap(LAND, 'MAP')
        for layer in m.listLayers():
            m.removeLayer(layer)
        m.spatialReference = arcpy.Raster(str(initial['path'])).spatialReference
        for g in source['grids']:
            for field, label in [('terrain', 'Ground elevation (m)'), ('shade', 'Diagnostic shaded relief, 15x')]:
                path = store/g[field]
                item = m.addDataFromPath(str(path))
                item.name = f"{g['block']} | {label} | part {g['band']}"
                item.visible = False
                expected[item.name] = path
        for row in rows:
            item = m.addDataFromPath(str(row['path']))
            item.name = f"{row['block']} | {REFERENCE}"
            item.visible = True
            expected[item.name] = row['path']
            by_name[item.name] = row
        markers = destination/'Coast_labels.shp'
        if not arcpy.Exists(str(markers)):
            arcpy.management.CreateFeatureclass(str(destination), markers.name, 'POINT', spatial_reference=m.spatialReference)
            arcpy.management.AddField(str(markers), 'LABEL', 'TEXT', field_length=40)
            with arcpy.da.InsertCursor(str(markers), ['SHAPE@XY', 'LABEL']) as cursor:
                for row in rows:
                    cursor.insertRow((row['point_on_join'], 'Checked plain'))
                    cursor.insertRow((row['label_points']['ocean'], 'Sea'))
        assert int(arcpy.management.GetCount(str(markers))[0]) == 2*len(rows)
        marker = m.addDataFromPath(str(markers))
        marker.name = 'Place labels'
        sym = marker.symbology
        sym.renderer.symbol.color = {'RGB':[41,56,54,85]}
        sym.renderer.symbol.size = 2
        marker.symbology = sym
        lc = marker.listLabelClasses()[0]
        lc.expression = '$feature.LABEL'
        marker.showLabels = True
        expected[marker.name] = markers
        layout = project.createLayout(10, 5.5, 'INCH', 'Coast position')
        frame = layout.createMapFrame(arcpy.Point(0, 0), m, 'Coast')
        frame.elementWidth = 10
        frame.elementHeight = 5.5
        def extent(row):
            return arcpy.Extent(*row['bounds'], spatial_reference=m.spatialReference)
        for row in sorted(rows, key=lambda r:r['block']):
            frame.camera.setExtent(extent(row))
            frame.createBookmark('Coast and drainage strip | '+row['block'])
        frame.camera.setExtent(extent(initial))
        m.exportToMAPX(str(work/'export.mapx'))
        doc = load_json(work/'export.mapx')
        definition = doc['mapDefinition']
        west,south,east,north = initial['bounds']
        definition['defaultExtent'] = dict(xmin=west, ymin=south, xmax=east, ymax=north,
                                           spatialReference=definition['spatialReference'])
        definition['defaultCamera'] = dict(type='CIMViewCamera', x=(west+east)/2, y=(north+south)/2,
                                            viewportWidth=-1, viewportHeight=-1)
        for layer in doc['layerDefinitions']:
            path = expected[layer['name']]
            connection = layer.get('dataConnection')
            if connection is None:
                connection = layer['featureTable']['dataConnection']
            connection.update(workspaceConnectionString='DATABASE='+str(path.parent), dataset=path.name)
            if layer['name'] in by_name or '15x' in layer['name']:
                colorizer = layer['colorizer']
                colorizer.update(stretchType='MinimumMaximum', stretchStatsType='GlobalStats',
                    gammaR=1., gammaG=1., gammaB=1., useGammaStretch=False,
                    useDefaultMapping=False, customStretchMinRed=0., customStretchMaxRed=255.,
                    customStretchMinGreen=0., customStretchMaxGreen=255.,
                    customStretchMinBlue=0., customStretchMaxBlue=255.)
                for suffix in ('Red','Green','Blue'):
                    colorizer['stretchStats'+suffix] = dict(type='StatsHistogram', min=0., max=255., mean=127.5,
                        stddev=64., limitMin=0., limitMax=255.)
        map_file.write_text(json.dumps(doc, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
        reopened = project.importDocument(str(map_file))
        assert len(reopened.listLayers()) == 26 and not reopened.listBrokenDataSources()
        assert len(reopened.listBookmarks()) == 5
        assert {l.name for l in reopened.listLayers() if l.visible} == set(by_name)|{'Place labels'}
        for layer in reopened.listLayers():
            assert Path(layer.dataSource).resolve() == expected[layer.name].resolve()
        assert abs(reopened.defaultCamera.X-(west+east)/2)<.00001
        frame.map = reopened
        frame.camera.setExtent(extent(initial))
        frame.exportToPNG(str(preview), resolution=120)
        from PIL import Image
        with Image.open(preview) as image:
            assert image.width>=1100 and image.height>=600
            colors=image.convert('RGB').resize((200,100)).getcolors(20000)
            assert colors and len(colors)>10
            # Confirm ArcGIS preserves the specified sea and regional-land colors.
            pixels = image.convert('RGB')
            blue = sum(n for n,c in pixels.getcolors(pixels.width*pixels.height) if max(abs(c[i]-[94,157,180][i]) for i in range(3))<=4)
            sage = sum(n for n,c in pixels.getcolors(pixels.width*pixels.height) if max(abs(c[i]-[215,217,185][i]) for i in range(3))<=4)
            assert blue>1000 and sage>1000, (blue,sage)
        write(args.out/'MAP.json',dict(status='PASS', map=str(map_file), preview=str(preview), identity=file_identity(map_file),
            preview_identity=file_identity(preview), context=file_identity(context_path), bookmarks=[b.name for b in reopened.listBookmarks()],
            visible_layers=list(by_name), broken_sources=0, sources_checked=len(expected), arcgis=arcpy.GetInstallInfo()['Version']))
        del frame,reopened,m,project,layout


if __name__ == '__main__':
    dispatch(main)
