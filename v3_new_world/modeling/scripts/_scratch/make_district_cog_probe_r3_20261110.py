"""Expose GDAL's original error bytes after rasterio's error decoder fails."""
from pathlib import Path
p=Path(__file__).parent;raw=(p/'district_cog_probe_20261110_r2.py').read_text(encoding='utf-8')
raw=raw.replace("OUT=B/'district_cog_probe_r2_20261110/out'","OUT=B/'district_cog_probe_r3_20261110/out'")
raw=raw.replace('results=[]',"import ctypes\ngdal=ctypes.CDLL(str(next((Path(rasterio.__file__).parent.parent/'rasterio.libs').glob('gdal-*.dll'))))\ngdal.CPLGetLastErrorMsg.restype=ctypes.c_char_p\nresults=[]")
old="except Exception as e:r.update(status='DIRECT_COG_FAILED',failure=str(e),traceback=traceback.format_exc())"
new="except Exception as e:r.update(status='DIRECT_COG_FAILED',failure=str(e),raw_gdal_error=gdal.CPLGetLastErrorMsg().decode('cp1252',errors='backslashreplace'),traceback=traceback.format_exc())"
assert raw.count(old)==1;raw=raw.replace(old,new).replace('for url in urls:', 'for url in urls[:1]:')
with (p/'district_cog_probe_20261110_r3.py').open('x',encoding='utf-8') as f:f.write(raw)
