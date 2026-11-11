"""Discriminate the failed native NC reader before retrying it."""
from pathlib import Path
import json,traceback
import rasterio
from rasterio.windows import Window
from pyproj import Transformer
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_nc_probe_r2_20261111/out';O.mkdir();W=O.with_name('work');W.mkdir();report=dict(probe_only=True)
try:
 with rasterio.open(B/'district_nc_samples_20261111/work/BDALTI-NC.gdb',NODATA_OR_MASK='-32768') as ds:
  report.update(driver=ds.driver,count=ds.count,epsg=ds.crs.to_epsg() if ds.crs else None,res=ds.res,dtypes=ds.dtypes,nodata=ds.nodata,scales=ds.scales,offsets=ds.offsets,mask_flags=[[str(f) for f in b] for b in ds.mask_flag_enums],tags=ds.tags(),definition=ds.tags(ns='xml:definition'),documentation=ds.tags(ns='xml:documentation'))
  x,y=Transformer.from_crs(4326,ds.crs,always_xy=True).transform(165.5,-21.5);r,c=ds.index(x,y);a=ds.read(1,window=Window(c-32,r-32,64,64),masked=True);report.update(valid=int(a.count()),minimum=float(a.min()),maximum=float(a.max()))
except Exception as e:report['failure']=repr(e);(W/'failure.txt').write_text(traceback.format_exc(),encoding='utf-8')
(O/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
