"""Open the delivered polar VRT using the installed ArcGIS Pro reader at actual numeric cells."""
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace
import argparse
import traceback
import arcpy
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
STORE=Path('F:/LP-terrain')

def main(a):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    prod=max(HERE.glob('install_r*/out/PUBLISHED.json'),key=lambda p:int(p.parents[1].name.split('_r')[-1]))
    named=HERE/'name_r1/out/PUBLISHED.json'
    if named.is_file():prod=named
    report=load_json(prod);src=STORE/report['polar_vrt'];cut=STORE/report['terrain']
    manifest=load_json(STORE/report['release'])
    assert file_identity(src)==manifest['files'][report['polar_vrt']]
    desc=arcpy.Raster(str(src));crop=arcpy.Raster(str(cut))
    assert desc.bandCount==2 and crop.bandCount==2 and desc.meanCellWidth==50. and desc.meanCellHeight==50.
    if report.get('projection_display_name'):
        assert desc.spatialReference.name==report['projection_display_name'] and desc.spatialReference.type=='Projected'
    locations=[]
    for j,k in [(66,200),(190,50),(287,319)]:
        x=crop.extent.XMin+50.*(k+.5);y=crop.extent.YMax-50.*(j+.5)
        vals=[]
        for p in (cut,src):
            results=[]
            for band in (1,2):
                raw=str(arcpy.management.GetCellValue(str(p),f'{x:.3f} {y:.3f}',str(band))[0]).strip()
                results.append(None if raw.lower() in ('nodata','no_data','nan') or raw.startswith('-9999') else float(raw.replace(',','.')))
            vals.append(results)
        assert vals[0][0] is not None and vals[0][0]>0. and vals[0][1] is None and vals[0]==vals[1],(x,y,vals)
        locations.append(dict(chart_rc=[j,k],xy_m=[x,y],terrain_and_stage=vals[1]))
    (a.out/'ARCGIS.json').write_text(json.dumps(dict(arcgis_version=arcpy.GetInstallInfo().get('Version'),source=report['polar_vrt'],identity=file_identity(src),
        bands=desc.bandCount,pitch=[desc.meanCellWidth,desc.meanCellHeight],spatial_reference=desc.spatialReference.name,coordinate_system_type=desc.spatialReference.type,projection=desc.spatialReference.projectionName,linear_unit=desc.spatialReference.linearUnitName,
        native_samples=locations),indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('out','work','root'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    try:main(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
