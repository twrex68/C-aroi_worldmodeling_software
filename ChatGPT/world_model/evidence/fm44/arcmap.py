"""Reopen the complete northern shore map and verify all eleven bookmarks."""
import argparse
from copy import deepcopy
import gc
import json
import os
from pathlib import Path
import tempfile
import traceback

import arcpy

from world_model.evidence.fm41.arcmap import STORE, REGIONAL, connect, get_cell, paired_samples, reopen
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
PRIOR_PLATES={'o893':2,'o881':2,'o928':2,'o2450':4,'o57':1}


def name_for(branch,plate,suffix):
    return f'LP-F{plate} {branch} {suffix}'


def verify_map(project,path,bounds,view,relief,former):
    actual=reopen(project,path,bounds,view,{},former['default_camera'])
    assert len(actual['bookmarks_m'])==11
    for key,value in former['bookmarks_m'].items():
        assert actual['bookmarks_m'][key]==value,(key,actual['bookmarks_m'][key],value)
    imported=project.importDocument(str(path))
    for label,source in relief.items():
        layer,=imported.listLayers(label)
        assert layer.visible and Path(layer.dataSource)==source
        del layer
    del imported
    return actual


def create_map(project,work,prior,view,branches,bounds):
    model=load_json(prior)
    definition=model['mapDefinition']
    layers=model['layerDefinitions']
    connect(next(row for row in layers if row['name']==REGIONAL),view)
    for index,(branch,data) in enumerate(branches.items(),7):
        layer=deepcopy(layers[0])
        layer.update(name=name_for(branch,data['plate'],'coast relief'),visibility=True,
            serviceLayerID=1+max(row.get('serviceLayerID',0) for row in layers))
        layer['uRI']=layer['uRI'].rsplit('/',1)[0]+f'/LPF{data["plate"]}{branch}_shade.json'
        connect(layer,STORE/data['relief'])
        layers.insert(index,layer)
        definition['layers'].insert(index,layer['uRI'])
    template=work/'input.mapx'
    template.write_text(json.dumps(model,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    current=project.importDocument(str(template))
    assert not current.listBrokenDataSources()
    layout=project.createLayout(10,8,'INCH','Fjord branch coast bookmarks')
    frame=layout.createMapFrame(arcpy.Point(0,0),current,'Coast')
    frame.elementWidth=10
    frame.elementHeight=8
    for branch,data in branches.items():
        name=name_for(branch,data['plate'],'branch and coast')
        x0,y0,x1,y1=bounds[name]
        frame.camera.setExtent(arcpy.Extent(x0-900,y0-900,x1+900,y1+900,spatial_reference=current.spatialReference))
        frame.createBookmark(name,'Native 50 m terrain, signed fjord profiles and open sea')
    export=work/'export.mapx'
    current.exportToMAPX(str(export))
    result=load_json(export)
    for item in ('defaultCamera','defaultExtent'):
        result['mapDefinition'][item]=definition[item]
    source={row['name']:row.get('dataConnection') or row['featureTable']['dataConnection'] for row in layers}
    for row in result['layerDefinitions']:
        connection=row.get('dataConnection') or row['featureTable']['dataConnection']
        connection.update(source[row['name']])
    delivered=work/'LP Northern Fjords.mapx'
    delivered.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    del frame,layout,current
    return delivered


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    note=load_json(next(HERE.glob('assemble_r*/out/ASSEMBLY.json')))
    assert note['status']=='PASS' and note['registry']==declared.record()['registry_sha256']
    manifest=load_json(STORE/note['release'])
    view=STORE/note['polar_vrt']
    assert file_identity(view)==manifest['files'][note['polar_vrt']]
    ds=arcpy.Raster(str(view))
    assert ds.meanCellWidth==ds.meanCellHeight==50. and ds.bandCount==2
    assert ds.spatialReference.name==note['projection_display_name']
    prior=load_json(HERE.parent/'fm43/arcmap_r1/out/ARCGIS.json')
    parent=STORE/prior['map_file']
    assert file_identity(parent)==prior['map_identity'] and prior['squares']==783
    a=load_json(HERE.parent/'fm39/arcmap_r1/out/ARCGIS.json')
    b=load_json(HERE.parent/'fm41/arcmap_r1/out/ARCGIS.json')
    c=load_json(HERE.parent/'fm42/arcmap_r1/out/ARCGIS.json')
    checked=[*a['coast_native_cells'],*(row for group in a['fixed_controls'].values() for row in group),
        *(row for group in b['new_coast_probes'].values() for row in group),b['o881_selected_dry_cell'],
        *c['new_o2450_probes'],*c['new_ordinary_probes'].values(),*prior['new_o57_probes']]
    assert len(checked)==65
    for row in checked:
        assert [get_cell(view,row['xy_m'],i) for i in (1,2)]==row['terrain_and_stage_m']
    bounds={name_for(key,PRIOR_PLATES[key],'branch and coast'):value
        for key,value in note['previous_local_extents'].items()}
    old_layers=load_json(parent)['layerDefinitions']
    relief={}
    for key,plate in PRIOR_PLATES.items():
        label=name_for(key,plate,'coast relief')
        old=next(row for row in old_layers if row['name']==label)['dataConnection']
        relief[label]=Path(old['workspaceConnectionString'].removeprefix('DATABASE='))/old['dataset']
    new={}
    for key,item in note['local_branches'].items():
        label=name_for(key,item['plate'],'coast relief')
        asset=STORE/item['relief']
        assert file_identity(asset)==manifest['files'][item['relief']]
        rgb=arcpy.Raster(str(asset))
        assert (rgb.height,rgb.width,rgb.bandCount,rgb.meanCellWidth)==(384,384,3,50.)
        relief[label]=asset
        bounds[name_for(key,item['plate'],'branch and coast')]=item['bounds']
        new[key]=paired_samples(view,STORE/item['source'],item['arcgis_probes'])
        assert all(row['terrain_and_stage_m'][0]<0. and row['terrain_and_stage_m'][1]==0. for row in new[key][:3])
        assert all(row['terrain_and_stage_m'][0]>0. and row['terrain_and_stage_m'][1] is None for row in new[key][3:])
    ordinary={plate:paired_samples(view,STORE/entry['terrain'],[entry['rc']])[0]
        for plate,entry in note['ordinary_arcgis_probes'].items()}
    blank=Path(arcpy.GetInstallInfo()['InstallDir'])/'Resources/ArcToolBox/Services/routingservices/data/Blank.aprx'
    with tempfile.TemporaryDirectory(dir=args.work,ignore_cleanup_errors=True) as tmp:
        work=Path(tmp)
        project_path=work/'review.aprx'
        arcpy.mp.ArcGISProject(str(blank)).saveACopy(str(project_path))
        project=arcpy.mp.ArcGISProject(str(project_path))
        document=create_map(project,work,parent,view,note['local_branches'],bounds)
        validated=verify_map(project,document,bounds,view,relief,prior)
        target=(view.parent.relative_to(STORE)/document.name).as_posix()
        tag=view.parent.name
        install=f'restart/fjords/v6/{tag}/ArcGIS.json'
        report=dict(status='PASS',ArcGIS_pro=arcpy.GetInstallInfo()['Version'],squares=note['squares'],
            exact_previous_probes=len(checked),branch_probes=new,additional_ordinary_probes=ordinary,
            map_file=target,map_identity=file_identity(document),numeric_source=note['polar_vrt'],**validated)
        journal=work/'ArcGIS.json'
        journal.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        output=publish(STORE,tag+'-arcgis',{target:(document,file_identity(document)),install:(journal,file_identity(journal))},
            dict(registry=note['registry'],assembly=note['release'],arcgis=install),load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json'),work)
        assert file_identity(STORE/target)==report['map_identity']
        assert verify_map(project,STORE/target,bounds,view,relief,prior)==validated
        (args.out/'ARCGIS.json').write_text(json.dumps(dict(**report,release=output['manifest'],installation=install),indent=2)+'\n',
            encoding='utf-8')
        del project,ds,rgb
        gc.collect()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('root','out','work'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    args.work.mkdir(parents=True,exist_ok=True)
    try:
        main(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
