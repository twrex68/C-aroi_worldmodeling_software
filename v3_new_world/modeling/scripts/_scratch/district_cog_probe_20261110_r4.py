"""Test installed GDAL's bounded COG reads, before any broad acquisition.
REUSE CHECK: c1_dem_anchors_v9 already uses rasterio/GDAL windows and averages.
This checks direct access to the same USGS native files exposed by its service.
"""
from pathlib import Path
import json,time,traceback
import numpy as np
import os
os.environ['GDAL_CURL_CA_BUNDLE']='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem'
os.environ['PROJ_CURL_CA_BUNDLE']='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem'
import rasterio
from rasterio.windows import Window
from rasterio.enums import Resampling
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
OUT=B/'district_cog_probe_r4_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir()
cat=json.loads((B/'district_public_catalogues_20261110/out/illinois_grand_prairie.json').read_text(encoding='utf-8'))
urls=[f['attributes']['URL'] for f in cat['features'] if '/13/TIFF/' in str(f['attributes'].get('URL',''))]
import ctypes
gdal=ctypes.CDLL(str(next((Path(rasterio.__file__).parent.parent/'rasterio.libs').glob('gdal-*.dll'))))
gdal.CPLGetLastErrorMsg.restype=ctypes.c_char_p
results=[]
with rasterio.Env(CURL_CA_BUNDLE='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem',GDAL_HTTP_CAINFO='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem',GDAL_CACHEMAX=64*2**20,GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='30',GDAL_HTTP_CONNECTTIMEOUT='10',GDAL_HTTP_MAX_RETRY='0',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif,.tiff'):
    for url in urls:
        start=time.monotonic();r=dict(url=url)
        try:
            with rasterio.open('/vsicurl/'+url) as src:
                r.update(crs=src.crs.to_string(),shape=[src.height,src.width],bounds=list(src.bounds),res=list(src.res),overviews=src.overviews(1),tags=src.tags())
                # Only read a tiny native witness inside the approved Illinois core.
                y,x=src.index(-88.60,40.15)
                if not (32<=x<src.width-32 and 32<=y<src.height-32):r['status']='HEADER_ONLY';results.append(r);continue
                a=src.read(1,window=Window(x-32,y-32,64,64),masked=True)
                np.savez_compressed(OUT/'illinois_native_witness.npz',height=a.filled(np.nan),valid=~np.ma.getmaskarray(a))
                r.update(status='NATIVE_WITNESS_RETAINED',valid_cells=int(a.count()),min=float(a.min()),max=float(a.max()))
        except Exception as e:r.update(status='DIRECT_COG_FAILED',failure=str(e),raw_gdal_error=gdal.CPLGetLastErrorMsg().decode('cp1252',errors='backslashreplace'),traceback=traceback.format_exc())
        r['seconds']=time.monotonic()-start;results.append(r)
with (OUT/'REPORT.json').open('x',encoding='utf-8') as f:json.dump(dict(results=results,layouts=0,terrain_attempts=0),f,indent=2)
