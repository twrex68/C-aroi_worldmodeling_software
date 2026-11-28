"""Create and reopen a two-layer ArcGIS Pro map positioned over the native hill relief."""
import os
import json
import tempfile
from pathlib import Path

from world_model.evidence.wa33.common import dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    import arcpy
    layer=load_json(HERE/'display_r1/out/DISPLAY.json')
    rgb=Path(layer['display']);raw=Path(layer['raw'])
    assert file_identity(rgb)==layer['display_identity'] and file_identity(raw)==layer['source_identity']
    reference=load_json(HERE.parent/'ma33/hillview_r4/out/RELIEF.json')
    assert reference['source_hash']==layer['source_identity']
    extent=arcpy.Raster(reference['rgb']).extent
    cx=(extent.XMax+extent.XMin)*.5;cy=(extent.YMax+extent.YMin)*.5
    full=arcpy.Raster(str(rgb));assert full.bandCount==4
    default=Path(arcpy.GetInstallInfo()['InstallDir'])/'Resources/ArcToolBox/Services/routingservices/data/Blank.aprx'
    dest=rgb.parent/'LP 35-65 hill country.mapx'
    names=['Hill country shaded relief','Land elevation and marine stage']
    with tempfile.TemporaryDirectory(dir=args.work,ignore_cleanup_errors=True) as tmp:
        tmp=Path(tmp)
        source=arcpy.mp.ArcGISProject(str(default))
        source.saveACopy(str(tmp/'hill.aprx'));del source
        project=arcpy.mp.ArcGISProject(str(tmp/'hill.aprx'))
        terrain=project.createMap('LP 35-65 hill country','MAP')
        for old in terrain.listLayers():terrain.removeLayer(old)
        terrain.spatialReference=full.spatialReference
        numerical=terrain.addDataFromPath(str(raw));numerical.name=names[1];numerical.visible=False
        visual=terrain.addDataFromPath(str(rgb));visual.name=names[0];visual.visible=True
        assert [t.name for t in terrain.listLayers()]==names
        tmpmap=tmp/'base.mapx'
        terrain.exportToMAPX(str(tmpmap))
        doc=load_json(tmpmap);m=doc['mapDefinition']
        m['defaultCamera']=dict(type='CIMViewCamera',x=cx,y=cy,viewportHeight=-1,viewportWidth=-1)
        m['defaultExtent']=dict(xmin=extent.XMin,ymin=extent.YMin,xmax=extent.XMax,ymax=extent.YMax,spatialReference=m['spatialReference'])
        for definition in doc['layerDefinitions']:
            path = rgb if definition['name'] == names[0] else raw
            definition['dataConnection']['workspaceConnectionString'] = 'DATABASE=' + str(path.parent)
        visual_def=next(v for v in doc['layerDefinitions'] if v['name']==names[0])
        assert visual_def['colorizer']['type']=='CIMRasterRGBColorizer'
        visual_def['colorizer']['stretchType']='None'
        check=tmp/'ready.mapx'
        check.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        saved=project.importDocument(str(check))
        assert not saved.listBrokenDataSources() and [Path(t.dataSource).resolve() for t in saved.listLayers()]==[rgb.resolve(),raw.resolve()]
        assert saved.listLayers()[0].visible and not saved.listLayers()[1].visible
        assert abs(saved.defaultCamera.X-cx)<1.e-5 and abs(saved.defaultCamera.Y-cy)<1.e-5
        with tempfile.NamedTemporaryFile(dir=dest.parent,suffix='.tmp',delete=False) as f:
            f.write(check.read_bytes());target=Path(f.name)
        os.replace(target,dest)
        deliver=project.importDocument(str(dest))
        assert not deliver.listBrokenDataSources() and len(deliver.listLayers())==2
        del project,terrain,saved,deliver,numerical,visual,full
    write(args.out/'MAP.json',dict(status='PASS',map_file=str(dest),map_identity=file_identity(dest),sources=[str(rgb),str(raw)],
                broken_sources=0,centre_lonlat=[cx,cy],map_unit='degrees on the Cearoi sphere',
                arcgis=arcpy.GetInstallInfo()['Version']))


if __name__=='__main__':
    dispatch(main)
