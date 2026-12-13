"""Package the F3 v4 and v5 review rasters and verify the toggle in ArcGIS Pro."""
import argparse
from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
import traceback

from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent


def main(work,out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    import arcpy

    previous = load_json(HERE.parent/'fv31/viewmap_r2/out/MAP.json')
    template = Path(previous['map_file'])
    assert file_identity(template)==previous['file']
    info_file = max(HERE.glob('map_r*/out/MAP.json'),key=lambda p:int(p.parents[1].name.rsplit('_r',1)[1]))
    info = load_json(info_file)
    folder = Path(info['folder'])
    paths = {k:Path(v) for k,v in info['layers'].items()}
    assert info['previous_relief_pixel_exact'] and info['detail_contours_drawn'] is False
    assert file_identity(paths['Fork elevation and stage'])==info['candidate_identity']
    assert file_identity(Path(info['review_image']))['sha256']==info['sha256']
    doc = load_json(template)
    doc['mapDefinition']['name']='LP-F3 fork relief'
    plain_names={'Refined fork (v4)':'Refined shaded relief (v5)',
                 'Previous fork (v3)':'Previous shaded relief (v4)'}
    contoured_names={'Refined fork (v4)':'Refined contours and relief (v5)',
                     'Previous fork (v3)':'Previous contours and relief (v4)'}
    assert file_identity(Path(info['native_relief_png']))==info['native_relief_identity']
    original=doc['layerDefinitions']
    assert [l['name'] for l in original[:2]]==list(plain_names)
    extra=[]
    next_id=1+max(l.get('serviceLayerID',0) for l in original)
    for i,layer in enumerate(original[:2]):
        optional=deepcopy(layer)
        parent=layer['uRI'].rsplit('/',1)[0]
        optional['uRI']=f'{parent}/F3_{"revised" if i==0 else "previous"}_contours.json'
        optional['serviceLayerID']=next_id+i
        optional['name']=contoured_names[layer['name']]
        extra.append(optional)
    doc['layerDefinitions']=original[:2]+extra+original[2:]
    order=doc['mapDefinition']['layers']
    assert order[:2]==[l['uRI'] for l in original[:2]]
    doc['mapDefinition']['layers']=order[:2]+[l['uRI'] for l in extra]+order[2:]
    assert len(set(doc['mapDefinition']['layers']))==8
    expected = {}
    for layer in doc['layerDefinitions']:
        lab = plain_names.get(layer['name'],layer['name'])
        layer['name'] = lab
        conn = layer['dataConnection']
        if lab in paths:
            path=paths[lab]
            conn['dataset']=path.name
            conn['workspaceConnectionString']='DATABASE='+str(path.parent)
        else:
            path = Path(conn['workspaceConnectionString'].removeprefix('DATABASE='))/conn['dataset']
        assert path.is_file(),path
        expected[lab]=path
        if lab in (*plain_names.values(),*contoured_names.values()):
            # Both opaque, grid-matched layers are visible. One click on the top
            # layer switches between the current candidate and the former right panel.
            layer['visibility']=lab in plain_names.values()
            layer['colorizer']['stretchType']='None'
        if lab=='Fork elevation and stage':
            layer['visibility']=False
            color=layer['colorizer']
            assert color['type']=='CIMRasterStretchColorizer' and color.get('bandIndex',0)==0
            stats=info['statistics']
            color['stretchStats']=dict(type='StatsHistogram',**stats,limitMin=stats['min'],limitMax=stats['max'])
            limits=[stats['min'],(stats['min']+stats['max'])/2,stats['max']]
            for item,val in zip(color['stretchClasses'],limits,strict=True):
                item['value']=val
                if 'label' in item:
                    item['label']=f'{val:.1f}'
    target=folder/'LP F3 fork relief.mapx'
    work.mkdir(parents=True,exist_ok=True)
    blank=Path(arcpy.GetInstallInfo()['InstallDir'])/'Resources/ArcToolBox/Services/routingservices/data/Blank.aprx'
    project=arcpy.mp.ArcGISProject(str(blank))
    project.saveACopy(str(work/'review.aprx'))
    del project
    project=arcpy.mp.ArcGISProject(str(work/'review.aprx'))
    project.homeFolder=str(folder)
    payload=(json.dumps(doc,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        candidate=Path(scratch)/target.name
        candidate.write_bytes(payload)
        checked=project.importDocument(str(candidate))
        # Every layer resolves from the explicit folder connections, independently
        # of the map document's own location and of the project default geodatabase.
        assert not checked.listBrokenDataSources()
        assert [l.name for l in checked.listLayers()][:4]==[*plain_names.values(),*contoured_names.values()]
        os.replace(candidate,target)
    delivered=project.importDocument(str(target))
    layers=delivered.listLayers()
    assert len(layers)==len(expected)==8 and not delivered.listBrokenDataSources()
    assert layers[0].visible and layers[1].visible and not any(l.isBasemapLayer for l in layers)
    assert [l.name for l in layers[:2]]==list(plain_names.values())
    assert not any(l.visible for l in layers[2:4])
    for layer in layers:
        assert Path(layer.dataSource).resolve()==expected[layer.name].resolve()
    raster=arcpy.Raster(str(paths['Fork elevation and stage']))
    assert raster.bandCount==2 and raster.width==520 and raster.height==440
    assert raster.meanCellWidth==50 and raster.meanCellHeight==50
    for lab in (*plain_names.values(),*contoured_names.values()):
        rgb=arcpy.Raster(str(paths[lab]))
        assert rgb.bandCount==3 and rgb.width==520 and rgb.height==440
    camera=delivered.defaultCamera
    centre=[(raster.extent.XMin+raster.extent.XMax)*.5,(raster.extent.YMin+raster.extent.YMax)*.5]
    assert abs(camera.X-centre[0])<250 and abs(camera.Y-centre[1])<250,(camera.X,camera.Y,centre)
    out.mkdir(parents=True,exist_ok=True)
    result=dict(status='PASS',map_file=str(target),file=file_identity(target),broken_sources=0,
                layers=[l.name for l in layers],default_visible=[l.name for l in layers if l.visible],
                arcgis=arcpy.GetInstallInfo()['Version'],camera_xy_m=[camera.X,camera.Y],native_terrain=info['candidate_identity'],
                native_relief_png=info['native_relief_png'],native_relief_identity=info['native_relief_identity'],
                default_relief_layers=list(plain_names.values()),optional_contour_layers=list(contoured_names.values()),
                paired_image=info['review_image'],paired_image_sha256=info['sha256'])
    (out/'MAP.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',required=True,type=Path)
    parser.add_argument('--work',required=True,type=Path)
    args,_=parser.parse_known_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        main(args.work,args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
