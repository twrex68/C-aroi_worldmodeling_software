"""Preserve the F3 default and verify coastal bookmarks on the new immutable ArcGIS map."""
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

from world_model.evidence.fm39.arcmap import REGIONAL, BOOKMARK as ORIGINAL_BOOKMARK, STORE, connect, paired_samples
from arcgis import get_cell
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent


def bookmark_name(name):
    return f'LP-F2 {name} branch and coast'


def layer_name(name):
    return f'LP-F2 {name} coast relief'


def extent(value):
    return [value.XMin,value.YMin,value.XMax,value.YMax]


def reopen(project, target, bounds, raster, contexts, default):
    imported=project.importDocument(str(target))
    assert not imported.listBrokenDataSources()
    layers=imported.listLayers()
    assert layers[0].name=='Refined shaded relief (v5)' and layers[0].visible
    camera=[imported.defaultCamera.X,imported.defaultCamera.Y]
    assert camera==default
    assert Path(imported.listLayers(REGIONAL)[0].dataSource)==raster
    visible=[layer.name for layer in layers if layer.visible]
    assert {'Northern LP coast','Northern shelf','Southeastern shelf','LP-F2 o893 coast relief'} <= set(visible)
    for name,path in contexts.items():
        layer=imported.listLayers(layer_name(name))[0]
        assert layer.visible and Path(layer.dataSource)==path
    layout=project.createLayout(10,8,'INCH','Coast bookmark verification')
    frame=layout.createMapFrame(arcpy.Point(0,0),imported,'Coast')
    frame.elementWidth=10
    frame.elementHeight=8
    positions={}
    assert {b.name for b in imported.listBookmarks()} >= set(bounds)
    for name,box in bounds.items():
        item,=imported.listBookmarks(name)
        frame.zoomToBookmark(item)
        actual=extent(frame.camera.getExtent())
        assert actual[0]<=box[0] and actual[1]<=box[1] and actual[2]>=box[2] and actual[3]>=box[3]
        positions[name]=actual
    del item,frame,layout,layers,imported
    return dict(visible_layers=visible,bookmarks_m=positions,default_camera=camera,broken_sources=0)


def map_export(project,work,prior,raster,contexts,bounds,origin):
    base=load_json(prior)
    layers=base['layerDefinitions']
    definition=base['mapDefinition']
    connect(next(layer for layer in layers if layer['name']==REGIONAL),raster)
    for index,(label,context) in enumerate(contexts.items(),3):
        shader=deepcopy(layers[0])
        shader.update(name=layer_name(label),visibility=True,
            serviceLayerID=1+max(layer.get('serviceLayerID',0) for layer in layers))
        shader['uRI']=shader['uRI'].rsplit('/',1)[0]+f'/LPF2{label}_shade.json'
        connect(shader,context)
        layers.insert(index,shader)
        definition['layers'].insert(index,shader['uRI'])
    input_path=work/'input.mapx'
    input_path.write_text(json.dumps(base,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    candidate=project.importDocument(str(input_path))
    assert not candidate.listBrokenDataSources()
    frame_layout=project.createLayout(10,8,'INCH','Bookmark positions')
    frame=frame_layout.createMapFrame(arcpy.Point(0,0),candidate,'Coast')
    frame.elementWidth=10
    frame.elementHeight=8
    for branch in contexts:
        name=bookmark_name(branch)
        x0,y0,x1,y1=bounds[name]
        frame.camera.setExtent(arcpy.Extent(x0-900,y0-900,x1+900,y1+900,spatial_reference=candidate.spatialReference))
        frame.createBookmark(name,'Native 50 m branch, dry wall and open-sea continuation')
    output=work/'export.mapx'
    candidate.exportToMAPX(str(output))
    data=load_json(output)
    for key in ('defaultCamera','defaultExtent'):
        data['mapDefinition'][key]=definition[key]
    absolute={layer['name']:layer.get('dataConnection') or layer['featureTable']['dataConnection'] for layer in layers}
    for layer in data['layerDefinitions']:
        destination=layer.get('dataConnection') or layer['featureTable']['dataConnection']
        destination.update(absolute[layer['name']])
    path=work/'LP Northern Fjords.mapx'
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    del frame,frame_layout,candidate
    return path,reopen(project,path,bounds,raster,contexts,origin)


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    located=next(HERE.glob('assemble_r*/out/ASSEMBLY.json'))
    note=load_json(located)
    assert note['registry']==declared.record()['registry_sha256'] and note['squares']==712
    manifest=load_json(STORE/note['release'])
    path=STORE/note['polar_vrt']
    assert file_identity(path)==manifest['files'][note['polar_vrt']]
    numeric=arcpy.Raster(str(path))
    assert numeric.bandCount==2 and numeric.meanCellWidth==50. and numeric.meanCellHeight==50.
    assert numeric.spatialReference.name==note['projection_display_name']
    previous=load_json(HERE.parent/'fm39/arcmap_r1/out/ARCGIS.json')
    prior=STORE/previous['map_file']
    assert file_identity(prior)==previous['map_identity']
    base=load_json(HERE.parent/'fm39/assemble_r1/out/ASSEMBLY.json')
    assert note['earlier_assembly']==base['release']
    old_probes=[*previous['coast_native_cells'],*(cell for group in previous['fixed_controls'].values() for cell in group)]
    for item in old_probes:
        values=[get_cell(path,item['xy_m'],band) for band in (1,2)]
        assert values==item['terrain_and_stage_m']
    contexts,bounds,points={}, {ORIGINAL_BOOKMARK:base['coast_bounds']}, {}
    for name,source in note['branches'].items():
        shader=STORE/source['relief']
        assert file_identity(shader)==manifest['files'][source['relief']]
        rgb=arcpy.Raster(str(shader))
        assert rgb.bandCount==3 and rgb.width==rgb.height==384 and rgb.meanCellWidth==50.
        contexts[name]=shader
        bounds[bookmark_name(name)]=source['bounds']
        locs=source['arcgis_probes']
        points[name]=paired_samples(path,STORE/source['source'],locs)
        assert all(cell['terrain_and_stage_m'][0]<0. and cell['terrain_and_stage_m'][1]==0. for cell in points[name][:6])
        assert all(cell['terrain_and_stage_m'][0]>0. and cell['terrain_and_stage_m'][1] is None for cell in points[name][6:])
    chosen,=paired_samples(path,STORE/note['branches']['o881']['source'],[(199,310)])
    assert chosen['terrain_and_stage_m'][0]>0. and chosen['terrain_and_stage_m'][1] is None
    x0,y0,x1,y1=note['branches']['o881']['bounds']
    unsupported=[x0+50.*310.5,y1-50.*172.5]
    inherited=[get_cell(STORE/note['earlier_vrt'],unsupported,band) for band in (1,2)]
    assert [get_cell(path,unsupported,band) for band in (1,2)]==inherited
    blank=Path(arcpy.GetInstallInfo()['InstallDir'])/'Resources/ArcToolBox/Services/routingservices/data/Blank.aprx'
    with tempfile.TemporaryDirectory(dir=args.work,ignore_cleanup_errors=True) as tmp:
        work=Path(tmp)
        project_path=work/'review.aprx'
        arcpy.mp.ArcGISProject(str(blank)).saveACopy(str(project_path))
        project=arcpy.mp.ArcGISProject(str(project_path))
        candidate,seen=map_export(project,work,prior,path,contexts,bounds,previous['default_camera'])
        name=(path.parent.relative_to(STORE)/candidate.name).as_posix()
        tag=path.parent.name
        index=f'restart/fjords/v6/{tag}/ArcGIS.json'
        result=dict(status='PASS', ArcGIS_pro=arcpy.GetInstallInfo()['Version'],squares=712,map_file=name,
            map_identity=file_identity(candidate),source=note['polar_vrt'],earlier_native_probes_exact=len(old_probes),
            new_coast_probes=points,o881_selected_dry_cell=chosen,o881_uncovered_background=inherited,**seen)
        journal=work/'ArcGIS.json'
        journal.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        publication=publish(STORE,tag+'-arcgis',{name:(candidate,file_identity(candidate)),index:(journal,file_identity(journal))},
            dict(registry=note['registry'],assembly=note['release'],arcgis=index),
            load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json'),work)
        assert file_identity(STORE/name)==result['map_identity']
        assert reopen(project,STORE/name,bounds,path,contexts,previous['default_camera'])==seen
        (args.out/'ARCGIS.json').write_text(json.dumps(dict(**result,release=publication['manifest'],installation=index),
            indent=2)+'\n',encoding='utf-8')
        del project,numeric,rgb
        gc.collect()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for field in ('root','out','work'):
        parser.add_argument('--'+field,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    args.work.mkdir(parents=True,exist_ok=True)
    try:
        main(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
