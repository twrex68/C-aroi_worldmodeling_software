"""Open the finished F2 terrain in ArcGIS Pro at its native location and verify both layers."""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile
import traceback

from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent


def view(work,out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    import arcpy
    old=load_json(EV/'fv32/viewmap_r1/out/MAP.json')
    template=Path(old['map_file'])
    assert file_identity(template)==old['file']
    layers=load_json(HERE/'display_r1/out/LAYERS.json')
    folder=Path(layers['folder'])
    doc=load_json(template)
    labels=['LP-F2 shaded relief','LP-F2 terrain and water surface']
    raw=[doc['layerDefinitions'][0],next(l for l in doc['layerDefinitions'] if l['name']=='Fork elevation and stage')]
    doc['mapDefinition']['name']='LP-F2 fjord and bay'
    doc['mapDefinition']['layers']=[l['uRI'] for l in raw]
    doc['layerDefinitions']=raw
    for idx,(record,label) in enumerate(zip(raw,labels,strict=True)):
        record['name']=label
        record['visibility']=not idx
        path=folder/layers['rgb' if not idx else 'terrain']
        conn=record['dataConnection']
        conn['workspaceConnectionString']='DATABASE='+str(folder)
        conn['dataset']=path.name
        if not idx:
            record['colorizer']['stretchType']='None'
        else:
            color=record['colorizer']
            stats=layers['statistics']
            color['stretchStats']=dict(type='StatsHistogram',**stats)
            for symbol,value in zip(color['stretchClasses'],[stats['min'],(stats['min']+stats['max'])/2,stats['max']],strict=True):
                symbol['value']=value
                if 'label' in symbol:symbol['label']=f'{value:.1f}'
    base=Path(arcpy.GetInstallInfo()['InstallDir'])/'Resources/ArcToolBox/Services/routingservices/data/Blank.aprx'
    terrain=arcpy.Raster(str(folder/layers['terrain']))
    assert terrain.bandCount==2 and terrain.meanCellWidth==50. and terrain.meanCellHeight==50.
    bounds=terrain.extent
    cx=(bounds.XMin+bounds.XMax)*.5
    cy=(bounds.YMin+bounds.YMax)*.5
    doc['mapDefinition']['defaultExtent'].update(xmin=bounds.XMin,ymin=bounds.YMin,xmax=bounds.XMax,ymax=bounds.YMax)
    doc['mapDefinition']['defaultCamera'].update(x=cx,y=cy)
    with tempfile.TemporaryDirectory(dir=work,ignore_cleanup_errors=True) as d:
        tmp=Path(d)
        project=arcpy.mp.ArcGISProject(str(base))
        project.saveACopy(str(tmp/'check.aprx'))
        del project
        project=arcpy.mp.ArcGISProject(str(tmp/'check.aprx'))
        source=tmp/'source.mapx'
        source.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        m=project.importDocument(str(source))
        assert [layer.name for layer in m.listLayers()]==labels and not m.listBrokenDataSources()
        candidate=tmp/'LP-F2 fjord and bay.mapx'
        shutil.copyfile(source,candidate)
        target=folder/candidate.name
        other=project.importDocument(str(candidate))
        assert not other.listBrokenDataSources() and other.listLayers()[0].visible
        assert abs(other.defaultCamera.X-cx)<50 and abs(other.defaultCamera.Y-cy)<50,(other.defaultCamera.X,other.defaultCamera.Y,cx,cy)
        shutil.copyfile(candidate,target)
        assert file_identity(target)==file_identity(candidate)
        final=project.importDocument(str(target))
        paths=[Path(lyr.dataSource).resolve() for lyr in final.listLayers()]
        assert not final.listBrokenDataSources() and paths==[(folder/layers[k]).resolve() for k in ['rgb','terrain']]
        assert final.listLayers()[0].visible and not final.listLayers()[1].visible
        del final, other, m, project, terrain
    report=dict(status='PASS',map_file=str(target),map_identity=file_identity(target),layers=labels,broken_sources=0,
                native_shading=layers['png'],source=layers['source'],arcgis=arcpy.GetInstallInfo()['Version'])
    (out/'MAP.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('work','out'):p.add_argument('--'+key,type=Path,required=True)
    a,_=p.parse_known_args()
    a.work.mkdir(exist_ok=True,parents=True)
    a.out.mkdir(exist_ok=True,parents=True)
    try:view(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
