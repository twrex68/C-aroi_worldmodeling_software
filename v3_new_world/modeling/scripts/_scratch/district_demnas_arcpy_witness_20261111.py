"""Independent ArcPy/native-crop witness and tile-level recovery diagnosis.
REUSE: district_gap_witness_20261111.py native-to-saved custody checks.
Read only the author's recovered geodatabase; never its private GP history.
"""
from pathlib import Path
import json,hashlib,os
import arcpy
import numpy as np
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_demnas_witness_20261111/out';O.mkdir();O.with_name('work').mkdir()
q=json.loads((B/'district_demnas_recovery_20261111/out/papua_mamberamo_hills.READBACK.json').read_text())
native=R/q['native_metadata']['native_crop']
with native.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==q['native_metadata']['native_crop_sha256']
with np.load(native) as z:a=z['height'];valid=z['valid'];tr=z['transform']
p=str(Path(q['source'])/q['raster_name']);r=arcpy.Raster(p);checks=[]
for row,col in [(0,0),(0,a.shape[1]-64),(a.shape[0]-64,0),(a.shape[0]-64,a.shape[1]-64),(a.shape[0]//2,a.shape[1]//2)]:
 ll=arcpy.Point(float(tr[2]+col*tr[0]),float(tr[5]+(row+64)*tr[4]))
 raw=arcpy.RasterToNumPyArray(r,ll,64,64,nodata_to_value=-9999);v=raw!=-9999
 assert np.array_equal(v,valid[row:row+64,col:col+64]),'ArcPy/GDAL mask differs'
 assert np.array_equal(raw[v],a[row:row+64,col:col+64][v]),'ArcPy/GDAL heights differ'
 checks.append(dict(row=row,col=col,valid_cells=int(v.sum()),passed=True))
tiles=[];feature=str(Path(q['source'])/'Papua_DEMNAS_12')
for name,geom in arcpy.da.SearchCursor(feature,['Name','SHAPE@']):
 e=geom.extent;point=arcpy.Point(e.XMin,e.YMin);w=round((e.XMax-e.XMin)/r.meanCellWidth);h=round((e.YMax-e.YMin)/r.meanCellHeight)
 raw=arcpy.RasterToNumPyArray(r,point,w,h,nodata_to_value=-9999);v=(raw!=-9999)&np.isfinite(raw)
 tiles.append(dict(name=name,bounds=[e.XMin,e.YMin,e.XMax,e.YMax],valid_cells=int(v.sum()),total_cells=int(v.size),valid_fraction=float(v.mean()),range=[float(raw[v].min()),float(raw[v].max())] if v.any() else None))
 tiles.sort(key=lambda t:t['name'])
plan=json.loads((B/'district_alternatives_probe_r2_20261111/out/DEMNAS_DOWNLOAD_PLAN.json').read_text())['requests'][0]
assert [t['name']+'.tif' for t in tiles]==sorted(plan['filenames'])
report=dict(passed=True,source=q['source'],source_raster=q['raster_name'],independent_reader='ArcPy',native_crop_sha256=q['native_metadata']['native_crop_sha256'],witnesses=checks,tiles=tiles,registered_grid_names_match=True,grid_valid_fraction=q['valid_cells']/q['total_cells'],scientific_qualification=False,layouts=0,terrain_attempts=0)
with (O/'REPORT.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(dict(passed=True,tiles=tiles)))
