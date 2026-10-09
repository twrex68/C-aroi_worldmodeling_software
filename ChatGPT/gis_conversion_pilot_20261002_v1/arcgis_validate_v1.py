"""Check copied pilot rasters using ArcGIS Pro's own licensed reader."""
from datetime import datetime,timezone
import json
import math
from pathlib import Path
import traceback
import hashlib
import numpy as np
import arcpy

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'arcgis_pro_20261003_v1'
REPORT=OUT/'ARCGIS_ENGINE_VALIDATION.json'
if REPORT.exists():
    raise FileExistsError(REPORT)
inputs=json.loads((OUT/'INPUTS.json').read_text(encoding='utf-8'))
arcpy.env.overwriteOutput=False
arcpy.env.addOutputsToMap=False
arcpy.env.workspace=str(OUT)
arcpy.env.scratchWorkspace=str(OUT)
arcpy.env.resamplingMethod='NEAREST'
result={'started_utc':datetime.now(timezone.utc).isoformat(),'install':arcpy.GetInstallInfo(),
        'license':arcpy.ProductInfo(),'rasters':[],'ui_tests':'not_yet_run'}
def checkpoint():
    (OUT/'ENGINE_PROGRESS.json').write_text(json.dumps(result,indent=2,default=str),encoding='utf-8')

geo=arcpy.SpatialReference(str(OUT/'data/crs/cearoi_geographic.prj'))
polar=arcpy.SpatialReference(str(OUT/'data/crs/cearoi_south_polar.prj'))
line=arcpy.Polyline(arcpy.Array([arcpy.Point(0,0),arcpy.Point(1,0)]),geo)
distance=line.getLength('GEODESIC','METERS')
result['sphere']={'name':geo.name,'radius_m':geo.semiMajorAxis,'degree_length_m':distance,
                  'passed':abs(distance-183470.23270012033)<1 and geo.semiMajorAxis==10512070}
result['polar_crs']={'name':polar.name,'projection':polar.projectionName,'radius_m':polar.semiMajorAxis}
for entry in inputs['rasters']:
    row={'file':entry['relative']}
    try:
        path=entry['path']
        raster=arcpy.Raster(path)
        row.update({'opened':True,'shape':[raster.height,raster.width],'pixel_type':raster.pixelType,
                    'crs':raster.spatialReference.exportToString(),'sphere_radius_m':raster.spatialReference.semiMajorAxis,
                    'nodata':str(raster.noDataValue),'bounds':[raster.extent.XMin,raster.extent.YMin,raster.extent.XMax,raster.extent.YMax]})
        with np.load(entry['expected'],allow_pickle=False) as src:
            expected=src['values']; mask=src['mask']
        try:
            sentinel=-999999.0 if expected.dtype.kind=='f' else 0
            actual=np.squeeze(raster.read(nodata_to_value=sentinel))
            same_shape=actual.shape==expected.shape
            row['array_read']={'shape':list(actual.shape),'dtype':str(actual.dtype),'same_shape':same_shape,
                               'valid_values_exact':bool(np.array_equal(actual[mask],expected[mask])) if same_shape else None,
                               'invalid_cells_sentinel':bool(np.all(actual[~mask]==sentinel)) if same_shape and (~mask).any() else None}
        except Exception as e:
            row['array_read']={'error':str(e)}
        controls=[]
        for point in entry['controls']:
            try:
                value=arcpy.management.GetCellValue(path,f"{point['x']:.15g} {point['y']:.15g}",'1').getOutput(0)
                is_missing=str(value).lower() in ('nodata','nan','none','')
                if point['valid']:
                    exact=(not is_missing) and np.asarray(float(value),dtype=entry['dtype']).item()==np.asarray(point['expected'],dtype=entry['dtype']).item()
                else:
                    exact=is_missing
                controls.append({**point,'arcgis_value':value,'passed':bool(exact)})
            except Exception as e:
                controls.append({**point,'error':str(e),'passed':False})
        row['controls']=controls
        row['control_values_and_masks_passed']=all(c['passed'] for c in controls)
        row['sphere_passed']=raster.spatialReference.semiMajorAxis==10512070
        row['file_unchanged']=hashlib.sha256(Path(path).read_bytes()).hexdigest()==entry['sha256']
        row['passed']=row['control_values_and_masks_passed'] and row['sphere_passed'] and row['file_unchanged']
        del raster
    except Exception as e:
        row.update({'opened':False,'passed':False,'error':str(e),'traceback':traceback.format_exc()})
    result['rasters'].append(row)
    checkpoint()
    print(f"{'PASS' if row['passed'] else 'FAIL'} {row['file']}",flush=True)
result['vrt']=[]
for relative in ['vrt/join.vrt','relocation_check/join.vrt']:
    try:
        vrt=arcpy.Raster(str(OUT/'data'/relative))
        actual=np.squeeze(vrt.read(nodata_to_value=-999999.0))
        with np.load(OUT/'expected/tile_join_z_dry.npz') as src:
            expected=src['values']; mask=src['mask']
        good=actual.shape==expected.shape and np.array_equal(actual[mask],expected[mask]) and np.all(actual[~mask]==-999999.0)
        result['vrt'].append({'file':relative,'passed':bool(good),'shape':list(actual.shape)})
    except Exception as e:
        result['vrt'].append({'file':relative,'passed':False,'error':str(e)})
result['all_engine_checks_passed']=result['sphere']['passed'] and all(r['passed'] for r in result['rasters']) and all(r['passed'] for r in result['vrt'])
result['finished_utc']=datetime.now(timezone.utc).isoformat()
REPORT.write_text(json.dumps(result,indent=2,default=str),encoding='utf-8')
print(json.dumps({'rasters':len(result['rasters']),'passed_rasters':sum(r['passed'] for r in result['rasters']),
                  'sphere':result['sphere'],'vrt':result['vrt'],'all_engine_checks_passed':result['all_engine_checks_passed']}),flush=True)
