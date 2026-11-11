"""Set the specific GDAL variable injected by rasterio._env at import.
The r3 raw error identified Schannel's non-ASCII certifi path. Installed
rasterio._env.pyx lines 59-61 set GDAL_CURL_CA_BUNDLE before the generic option.
"""
from pathlib import Path
p=Path(__file__).parent;raw=(p/'district_cog_probe_20261110_r3.py').read_text(encoding='utf-8')
raw=raw.replace("OUT=B/'district_cog_probe_r3_20261110/out'","OUT=B/'district_cog_probe_r4_20261110/out'")
ca='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem'
raw=raw.replace('import rasterio\n',"import os\nos.environ['GDAL_CURL_CA_BUNDLE']="+repr(ca)+"\nos.environ['PROJ_CURL_CA_BUNDLE']="+repr(ca)+"\nimport rasterio\n")
raw=raw.replace('for url in urls[:1]:','for url in urls:')
with (p/'district_cog_probe_20261110_r4.py').open('x',encoding='utf-8') as f:f.write(raw)
