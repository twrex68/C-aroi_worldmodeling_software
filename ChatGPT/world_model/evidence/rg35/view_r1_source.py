"""Create an ArcGIS Pro map with a named bookmark at each completed eastern join."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent

def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    import arcpy
    policy=load_json(POLICY);store=Path(policy['destination'])
    report=load_json(HERE/'eastdisplay_r1/out/DISPLAY.json');rows=report['grids']
    assert len(rows)==10 and report['status']=='PASS'
    default=Path(arcpy.GetInstallInfo()['InstallDir'])/'Resources/ArcToolBox/Services/routingservices/data/Blank.aprx'
    names={};bookmarks={};locations={}
    with TemporaryDirectory(dir=args.work,ignore_cleanup_errors=True) as t:
        work=Path(t)
        origin=arcpy.mp.ArcGISProject(str(default));origin.saveACopy(str(work/'east.aprx'));del origin
        project=arcpy.mp.ArcGISProject(str(work/'east.aprx'))
        m=project.createMap('LP eastern coastal joins','MAP')
        for layer in m.listLayers():m.removeLayer(layer)
        first=arcpy.Raster(str(store/rows[0]['shade']));m.spatialReference=first.spatialReference;del first
        for row in rows:
            name=row['block']+' '+row['site'].rsplit('_',1)[-1]
            bounds=bookmarks.setdefault(name,list(row['bounds']))
            l,b,r,t=row['bounds'];bounds[:]=[min(l,bounds[0]),min(b,bounds[1]),max(r,bounds[2]),max(t,bounds[3])]
            for key,label in [('terrain','elevation in metres'),('shade','shaded relief')]:
                path=store/row[key];layer=m.addDataFromPath(str(path))
                layer.name=f"{name} · part {row['band']} · {label}"
                layer.visible=key=='shade'
                names[layer.name]=path;locations[layer.name]=key
        layout=project.createLayout(11,8.5,'INCH','Position coastal bookmarks')
        frame=layout.createMapFrame(arcpy.Point(.3,.3),m,'Coast')
        frame.elementWidth=10.;frame.elementHeight=7.5
        for name,b in sorted(bookmarks.items()):
            frame.camera.setExtent(arcpy.Extent(*b,spatial_reference=m.spatialReference))
            frame.createBookmark('Block '+name)
        assert len(m.listBookmarks())==5
        first_name='41/75 00';b=bookmarks[first_name]
        m.exportToMAPX(str(work/'source.mapx'))
        doc=load_json(work/'source.mapx');d=doc['mapDefinition']
        cx=(b[0]+b[2])/2;cy=(b[1]+b[3])/2
        d['defaultExtent']=dict(xmin=b[0],ymin=b[1],xmax=b[2],ymax=b[3],spatialReference=d['spatialReference'])
        d['defaultCamera']=dict(type='CIMViewCamera',x=cx,y=cy,viewportWidth=-1,viewportHeight=-1)
        for layer in doc['layerDefinitions']:
            path=names[layer['name']];conn=layer['dataConnection']
            conn.update(workspaceConnectionString='DATABASE='+str(path.parent),dataset=path.name)
            if locations[layer['name']]=='shade':layer['colorizer']['stretchType']='None'
        name='LP eastern coastal joins.mapx'
        file=work/name;file.write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        path='/'.join(rows[0]['shade'].split('/')[:-1])+'/map-'+file_identity(file)['sha256'][:12]+'/'+name
        out=project.importDocument(str(file))
        assert not out.listBrokenDataSources() and len(out.listBookmarks())==5
        assert {l.name for l in out.listLayers()}==set(names) and sum(l.visible for l in out.listLayers())==10
        # Both source and installed imports reopen from the absolute F-drive paths.
        tag=file_identity(file)['sha256'][:12]
        pub=publish(store,'five-east-coasts-arcgis-'+tag,{path:(file,file_identity(file))},dict(map=path,bookmarks=sorted(bookmarks)),policy,work)
        opened=project.importDocument(str(store/path))
        assert not opened.listBrokenDataSources() and len(opened.listLayers())==20
        assert {v.name for v in opened.listBookmarks()}=={'Block '+s for s in bookmarks}
        assert abs(opened.defaultCamera.X-cx)<.00001 and abs(opened.defaultCamera.Y-cy)<.00001
        for layer in opened.listLayers():
            assert Path(layer.dataSource).resolve()==names[layer.name].resolve()
        del opened,out,frame,m,project,layout
    write(args.out/'MAP.json',dict(status='PASS',map=path,release=pub,bookmarks=sorted(bookmarks),visible_relief_grids=10,
               optional_numerical_grids=10,broken_sources=0,initial_block=first_name,arcgis_version=arcpy.GetInstallInfo()['Version']))

if __name__=='__main__':dispatch(main)
