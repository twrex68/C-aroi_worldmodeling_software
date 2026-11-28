"""Open a local copy of the real VRT in ArcGIS Pro and read a small patch at each sill."""
import argparse
import json
import os
from pathlib import Path
from xml.etree import ElementTree
import numpy as np
from world_model.obligations import declared

HERE=Path(__file__).resolve().parent
def main(work,out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    import arcpy
    from cearoi_native_geom_v1 import NativeTransform
    from world_model.safe_io import file_identity
    TRANSFORM='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
    assert file_identity(Path(os.environ['CEAROI_ROOT'])/TRANSFORM)['sha256']=='c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'
    from world_model.safe_io import load_json
    meta=load_json(HERE.parent/'nc29/present_r5/out/GIS.json')
    store=Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])
    source=store/meta['gis_mosaic']
    tree=ElementTree.parse(source)
    for item in tree.iter('SourceFilename'):
        if item.get('relativeToVRT')=='1':
            item.text=(source.parent/item.text).resolve().as_posix()
            item.set('relativeToVRT','0')
    work.mkdir(parents=True,exist_ok=True)
    local=work/source.name
    tree.write(local,encoding='utf-8',xml_declaration=True)
    raster=arcpy.Raster(str(local))
    assert raster.bandCount==2 and raster.meanCellWidth==raster.meanCellHeight==50.
    tx=NativeTransform.from_json(Path(os.environ['CEAROI_ROOT'])/TRANSFORM)
    radius=10512070.;n=np.sin(np.radians(70.));t0=np.tan(np.pi/4+np.radians(70)/2)
    scale=radius*np.cos(np.radians(70.))*t0**n/n
    rows=[]
    for i in (1,2):
        ref=load_json(store/f'restart/fjords/r13-{i}/revised-grid.json')
        lat,lon=tx.latlon(*ref['face_native_yx'])
        rho=scale/np.tan(np.pi/4+np.radians(lat)/2)**n
        angle=n*np.radians(lon-68)
        x=rho*np.sin(angle);y=scale/t0**n-rho*np.cos(angle)
        window=arcpy.RasterToNumPyArray(raster,arcpy.Point(x-500,y-500),21,21,-9999.)
        assert window.shape==(2,21,21)
        both=(window[0]==-170.)&(window[1]==0.)
        assert both.any()
        rows.append(dict(mouth=i,longitude=float(lon),latitude=float(lat),
                         x_m=float(x),y_m=float(y),sample_bed_m=-170.,sample_stage_m=0.))
    out.mkdir(parents=True,exist_ok=True)
    (out/'ARCGIS.json').write_text(json.dumps(dict(version=arcpy.GetInstallInfo()['Version'],original=str(source),bands=raster.bandCount,sills=rows),indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('work','out'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:
        main(a.work,a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
