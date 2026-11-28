"""Create and reopen an ArcGIS Pro map with the measured fork and the two offshore valleys."""
import argparse,json,os,traceback
from pathlib import Path
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
HERE=Path(__file__).resolve().parent

def main(out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    import arcpy
    info=load_json(HERE/'view_r1/out/SOURCES.json');layers=info['layers']
    folder=Path(info['folder'])
    saved=out.parent/'w'/'review.aprx';saved.parent.mkdir(exist_ok=True,parents=True)
    base=Path(arcpy.GetInstallInfo()['InstallDir'])/'Resources/ArcToolBox/Services/routingservices/data/Blank.aprx'
    project=arcpy.mp.ArcGISProject(str(base));project.saveACopy(str(saved));del project
    project=arcpy.mp.ArcGISProject(str(saved));project.homeFolder=str(folder)
    m=project.createMap('LP-F3 fork and submarine valleys')
    for layer in m.listLayers():m.removeLayer(layer)
    m.spatialReference=arcpy.Describe(layers['Revised fork']).spatialReference
    lookup={};top=None
    for name in ('Northern LP coast','Southeastern shelf','Northern shelf','Fork elevation and stage','Original fork','Revised fork'):
        path=layers[name];layer=m.addDataFromPath(path);layer.name=name
        if top:m.moveLayer(top,layer,'BEFORE')
        top=layer
        layer.visible=name not in ('Fork elevation and stage','Original fork')
        if name in ('Southeastern shelf','Northern shelf','Fork elevation and stage'):
            sy=layer.symbology;sy.updateColorizer('RasterStretchColorizer')
            sy.colorizer.band=0;sy.colorizer.stretchType='MinimumMaximum'
            ramps=project.listColorRamps('Bathymetry #2')
            if ramps:sy.colorizer.colorRamp=ramps[0]
            layer.symbology=sy
        lookup[Path(path).name.lower()]=Path(path)
    cam=m.defaultCamera;cam.setExtent(arcpy.Describe(layers['Revised fork']).extent);m.defaultCamera=cam
    target=folder/'LP fjord comparison and shelf.mapx';m.exportToMAPX(str(target))
    doc=json.loads(target.read_text(encoding='utf-8-sig'))
    for entry in doc['layerDefinitions']:
        con=entry['dataConnection'];p=lookup[Path(con['dataset']).name.lower()]
        con['dataset']=p.name;con['workspaceConnectionString']='DATABASE='+str(p.parent)
    target.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    test=project.importDocument(str(target))
    assert not test.listBrokenDataSources() and not any(l.isBasemapLayer for l in test.listLayers())
    ls=test.listLayers();assert len(ls)==6 and ls[0].name=='Revised fork' and ls[0].visible
    for layer in ls:assert Path(layer.dataSource).resolve()==Path(layers[layer.name]).resolve()
    assert arcpy.Raster(layers['Fork elevation and stage']).bandCount==2
    assert all(arcpy.Raster(layers[k]).meanCellWidth==250 for k in ('Northern shelf','Southeastern shelf'))
    (out/'MAP.json').write_text(json.dumps(dict(status='PASS',map_file=str(target),file=file_identity(target),layers=[x.name for x in ls],
              broken_sources=0,arcgis=arcpy.GetInstallInfo()['Version']),indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:main(a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
