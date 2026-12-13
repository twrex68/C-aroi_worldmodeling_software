"""Make an ArcGIS map with direct 800 m overview rendering and automatic 50 m detail at local scales."""
import argparse
import json
import os
import time
import traceback
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
def main(out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    import arcpy
    view=load_json(HERE/'export_r1/out/VIEW.json')
    folder=Path(view['folder'])
    terrain=Path(view['terrain_vrt'])
    context=load_json(HERE/'build_r1/out/CONTEXT.json')
    overview=Path(context[-1]['file'])
    active=ET.parse(terrain).getroot()
    assert (int(active.get('rasterXSize')),int(active.get('rasterYSize')))==(143360,77824)
    assert len(active.findall('VRTRasterBand'))==2
    for ref in active.findall('.//SourceFilename'):
        assert (folder/ref.text).is_file(),ref.text
    inputs=ET.parse(terrain)
    stats=[]
    for b in inputs.findall('VRTRasterBand'):
        d={e.get('key'):float(e.text) for e in b.findall('Metadata/MDI') if e.get('key') in ('STATISTICS_MINIMUM','STATISTICS_MAXIMUM','STATISTICS_MEAN','STATISTICS_STDDEV')}
        stats.append([int(b.get('band'))]+[d['STATISTICS_'+name] for name in ('MINIMUM','MAXIMUM','MEAN','STDDEV')])
    # Explicit statistics are only for display and are calculated from the already built overview.
    arcpy.management.SetRasterProperties(str(terrain),statistics=stats)
    view_map=folder/'Northern LP fjords.mapx'
    jobproject=out.parent/'w/ArcGIS-view.aprx'
    jobproject.parent.mkdir(parents=True,exist_ok=True)
    blank=Path(arcpy.GetInstallInfo()['InstallDir'])/'Resources/ArcToolBox/Services/routingservices/data/Blank.aprx'
    aprx=arcpy.mp.ArcGISProject(str(blank))
    aprx.saveACopy(str(jobproject))
    del aprx
    project=arcpy.mp.ArcGISProject(str(jobproject))
    project.homeFolder=str(folder)
    m=project.createMap('Northern LP fjords')
    for layer in m.listLayers():m.removeLayer(layer)
    m.spatialReference=arcpy.Describe(str(overview)).spatialReference
    overview_layer=m.addDataFromPath(str(overview))
    overview_layer.name='Northern LP coast | Zoom To Layer for all five plates'
    detail=m.addDataFromPath(str(terrain))
    detail.name='50 m terrain and seabed | metres'
    sy=detail.symbology
    sy.updateColorizer('RasterStretchColorizer')
    sy.colorizer.band=0;sy.colorizer.stretchType='MinimumMaximum'
    ramps=project.listColorRamps('Bathymetry #2')
    if ramps:sy.colorizer.colorRamp=ramps[0]
    detail.symbology=sy
    # In ArcGIS minThreshold hides this layer when zoomed out beyond this scale.
    detail.minThreshold=1500000
    m.moveLayer(overview_layer,detail,'BEFORE')
    # The overview stays under the 50 m data so the geographic context survives local NoData holes.
    for i,title in ((0,'Upper redrawn fjord mouth'),(1,'Lower-right redrawn fjord mouth')):
        loc=m.addDataFromPath(context[i]['file'])
        loc.name=title+' | 50 m colour relief'
        loc.minThreshold=1800000
        m.moveLayer(detail,loc,'BEFORE')
    cam=m.defaultCamera
    cam.setExtent(arcpy.Describe(context[0]['file']).extent)
    m.defaultCamera=cam
    m.exportToMAPX(str(view_map))
    assert view_map.is_file() and view_map.stat().st_size>2000
    # Re-open the map as delivered, check path resolution, visibility and both known physical samples.
    exported=json.loads(view_map.read_text(encoding='utf-8-sig'))
    for entry in exported['layerDefinitions']:
        connection=entry['dataConnection']
        dataset=connection['dataset']
        assert (folder/dataset).is_file()
        connection['workspaceConnectionString']='DATABASE='+str(folder)
    view_map.write_text(json.dumps(exported,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    again=project.importDocument(str(view_map))
    broken=[l.name for l in again.listBrokenDataSources()]
    bases=[l.name for l in again.listLayers() if l.isBasemapLayer]
    assert not broken and not bases,(broken,bases,[(l.name,l.dataSource) for l in again.listLayers()])
    raster=arcpy.Raster(str(terrain))
    overview_raster=arcpy.Raster(str(overview))
    start=time.monotonic()
    for s in load_json(HERE.parent/'wc30/arc_r3/out/ARCGIS.json')['sills']:
        grid=arcpy.RasterToNumPyArray(raster,arcpy.Point(s['x_m']-500,s['y_m']-500),21,21,-9999.)
        assert ((grid[0]==-170)&(grid[1]==0)).any()
    assert raster.bandCount==2 and overview_raster.bandCount==3
    (out/'ARCGIS.json').write_text(json.dumps(dict(status='PASS',arcgis_pro=arcpy.GetInstallInfo()['Version'],
            map_file=str(view_map),map_identity=file_identity(view_map),overview=str(overview),detail=str(terrain),
            verified_sills=2,scale_cutoff=1500000,measured_sill_read_seconds=time.monotonic()-start,
            layers=[l.name for l in again.listLayers()]),indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
