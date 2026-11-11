"""Diagnose the GDAL error's non-UTF8 path with an existing ASCII CA bundle.
Certificate validation remains enabled; no trust root or system file changes.
"""
from pathlib import Path
import hashlib
p=Path(__file__).parent;source=p/'district_cog_probe_20261110.py';raw=source.read_text(encoding='utf-8')
raw=raw.replace("OUT=B/'district_cog_probe_20261110/out'","OUT=B/'district_cog_probe_r2_20261110/out'")
old="with rasterio.Env(GDAL_CACHEMAX=64*2**20,"
ca=Path('C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem')
assert ca.exists();ca.as_posix().encode('ascii')
assert raw.count(old)==1;raw=raw.replace(old,"with rasterio.Env(CURL_CA_BUNDLE="+repr(ca.as_posix())+",GDAL_HTTP_CAINFO="+repr(ca.as_posix())+",GDAL_CACHEMAX=64*2**20,")
dest=p/'district_cog_probe_20261110_r2.py'
with dest.open('x',encoding='utf-8') as f:f.write(raw)
print(dict(parent_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),ca_sha256=hashlib.sha256(ca.read_bytes()).hexdigest()))
