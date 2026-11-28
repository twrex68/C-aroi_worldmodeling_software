"""Add the o57 bookmark without moving the approved F3 opening view."""
import argparse
from copy import deepcopy
import gc
import json
import os
from pathlib import Path
import tempfile
import traceback

import arcpy

from world_model.evidence.fm41.arcmap import (STORE, REGIONAL, ORIGINAL_BOOKMARK,
    bookmark_name, connect, get_cell, paired_samples, reopen)
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
BOOKMARK='LP-F1 o57 branch and coast'
LAYER='LP-F1 o57 coast relief'


def read_map(project,path,bounds,view,others,shader,origin):
    verification=reopen(project,path,bounds,view,others,origin)
    as_map=project.importDocument(str(path))
    layer,=as_map.listLayers(LAYER)
    assert layer.visible and Path(layer.dataSource)==shader
    del layer,as_map
    return verification


def export_map(project,work,previous,view,shader,bounds):
    model=load_json(previous)
    definition=model['mapDefinition']
    layers=model['layerDefinitions']
    connect(next(row for row in layers if row['name']==REGIONAL),view)
    added=deepcopy(layers[0])
    added.update(name=LAYER, visibility=True,serviceLayerID=1+max(row.get('serviceLayerID',0) for row in layers))
    added['uRI']=added['uRI'].rsplit('/',1)[0]+'/LPF1o57_shade.json'
    connect(added,shader)
    layers.insert(5,added)
    definition['layers'].insert(5,added['uRI'])
    stage=work/'input.mapx'
    stage.write_text(json.dumps(model,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    active=project.importDocument(str(stage))
    assert not active.listBrokenDataSources()
    layout=project.createLayout(10,8,'INCH','Coast bookmark')
    frame=layout.createMapFrame(arcpy.Point(0,0),active,'Coast')
    frame.elementWidth=10
    frame.elementHeight=8
    x0,y0,x1,y1=bounds[BOOKMARK]
    frame.camera.setExtent(arcpy.Extent(x0-900,y0-900,x1+900,y1+900,spatial_reference=active.spatialReference))
    frame.createBookmark(BOOKMARK,'Native 50 m branch, dry wall and open-sea continuation')
    exported=work/'export.mapx'
    active.exportToMAPX(str(exported))
    result=load_json(exported)
    for key in ('defaultCamera','defaultExtent'):
        result['mapDefinition'][key]=definition[key]
    sources={row['name']:row.get('dataConnection') or row['featureTable']['dataConnection'] for row in layers}
    for row in result['layerDefinitions']:
        destination=row.get('dataConnection') or row['featureTable']['dataConnection']
        destination.update(sources[row['name']])
    output=work/'LP Northern Fjords.mapx'
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    del frame,layout,active
    return output


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    note=load_json(next(HERE.glob('assemble_r*/out/ASSEMBLY.json')))
    assert note['status']=='PASS' and note['registry']==declared.record()['registry_sha256']
    assert note['squares']==783
    release=load_json(STORE/note['release'])
    view=STORE/note['polar_vrt']
    shade=STORE/note['relief']
    for path in (view,shade):
        assert file_identity(path)==release['files'][path.relative_to(STORE).as_posix()]
    raster=arcpy.Raster(str(view))
    assert raster.meanCellWidth==raster.meanCellHeight==50. and raster.bandCount==2
    assert raster.spatialReference.name==note['projection_display_name']
    rgb=arcpy.Raster(str(shade))
    assert rgb.width==rgb.height==384 and rgb.bandCount==3 and rgb.meanCellWidth==50.
    early=load_json(HERE.parent/'fm39/assemble_r1/out/ASSEMBLY.json')
    last=load_json(HERE.parent/'fm41/assemble_r2/out/ASSEMBLY.json')
    previous_assembly=load_json(HERE.parent/'fm42/assemble_r2/out/ASSEMBLY.json')
    prior=load_json(HERE.parent/'fm42/arcmap_r1/out/ARCGIS.json')
    three=load_json(HERE.parent/'fm41/arcmap_r1/out/ARCGIS.json')
    assert note['previous_assembly']==previous_assembly['release']
    old_map=STORE/prior['map_file']
    assert file_identity(old_map)==prior['map_identity']
    types=load_json(HERE.parent/'fm39/arcmap_r1/out/ARCGIS.json')
    original=[*types['coast_native_cells'],*(p for pts in types['fixed_controls'].values() for p in pts),
        *(p for pts in three['new_coast_probes'].values() for p in pts),three['o881_selected_dry_cell'],
        *prior['new_o2450_probes'],*prior['new_ordinary_probes'].values()]
    for p in original:
        assert [get_cell(view,p['xy_m'],i) for i in (1,2)]==p['terrain_and_stage_m']
    tests=paired_samples(view,STORE/note['source_o57'],note['o57_arcgis_probes'])
    assert len(tests)==9 and all(p['terrain_and_stage_m'][0]<0. and p['terrain_and_stage_m'][1]==0. for p in tests[:6])
    assert all(p['terrain_and_stage_m'][0]>0. and p['terrain_and_stage_m'][1] is None for p in tests[6:])
    surrounds={'o893':STORE/early['relief'],**{name:STORE/data['relief'] for name,data in last['branches'].items()}}
    extent={ORIGINAL_BOOKMARK:early['coast_bounds'],BOOKMARK:note['o57_bounds'],
        'LP-F4 o2450 branch and coast':previous_assembly['o2450_bounds'],
        **{bookmark_name(name):data['bounds'] for name,data in last['branches'].items()}}
    blank=Path(arcpy.GetInstallInfo()['InstallDir'])/'Resources/ArcToolBox/Services/routingservices/data/Blank.aprx'
    with tempfile.TemporaryDirectory(dir=args.work,ignore_cleanup_errors=True) as tmp:
        work=Path(tmp)
        draft=work/'review.aprx'
        arcpy.mp.ArcGISProject(str(blank)).saveACopy(str(draft))
        project=arcpy.mp.ArcGISProject(str(draft))
        stage=export_map(project,work,old_map,view,shade,extent)
        checked=read_map(project,stage,extent,view,surrounds,shade,prior['default_camera'])
        destination=(view.parent.relative_to(STORE)/stage.name).as_posix()
        prefix=view.parent.name
        index=f'restart/fjords/v6/{prefix}/ArcGIS.json'
        proof=dict(status='PASS',ArcGIS_pro=arcpy.GetInstallInfo()['Version'],squares=note['squares'],
            preserved_earlier_native_probes=len(original),new_o57_probes=tests,
            map_file=destination,map_identity=file_identity(stage),numeric_source=note['polar_vrt'],**checked)
        receipt=work/'ArcGIS.json'
        receipt.write_text(json.dumps(proof,indent=2)+'\n',encoding='utf-8')
        installed=publish(STORE,prefix+'-arcgis',{destination:(stage,file_identity(stage)),index:(receipt,file_identity(receipt))},
            dict(registry=note['registry'],assembly=note['release'],arcgis=index),load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json'),work)
        assert file_identity(STORE/destination)==proof['map_identity']
        assert read_map(project,STORE/destination,extent,view,surrounds,shade,prior['default_camera'])==checked
        (args.out/'ARCGIS.json').write_text(json.dumps(dict(**proof,release=installed['manifest'],installation=index),indent=2)+'\n',
            encoding='utf-8')
        del project,raster,rgb
        gc.collect()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('root','work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    args.work.mkdir(parents=True,exist_ok=True)
    try:
        main(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise

