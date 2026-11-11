"""Prepare a fixed-footprint GSI protocol sample using retained official URLs.
REUSE CHECK: existing raw-GIS v8 handles bounded download and failure evidence;
the fixed WCS preparation recipes supply AEQD support geometry. No acquisition
or terrain runs here. All source geography and selection comes from config.
"""
from pathlib import Path
import hashlib,json,math,sys,zipfile
from pyproj import CRS,Transformer
root=Path(__file__).resolve().parents[4]
cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
parent=root/cfg['campaign'];parent.mkdir()
lat,lon=cfg['centre_wgs84'];half=cfg['support_km']*500;zoom=cfg['zoom']
local=CRS.from_proj4(f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m +no_defs')
to_geo=Transformer.from_crs(local,4326,always_xy=True)
samples=[]
for label,x,y in [('centre',0,0),('southwest',-half,-half),('southeast',half,-half),('northwest',-half,half),('northeast',half,half)]:
    east,north=to_geo.transform(x,y);r=math.radians(north);n=2**zoom
    tx=math.floor((east+180)/360*n);ty=math.floor((1-math.asinh(math.tan(r))/math.pi)*n/2)
    samples.append(dict(id=label,lat=north,lon=east,zoom=zoom,x=tx,y=ty,
        url=cfg['template'].format(z=zoom,x=tx,y=ty),nominal_ground_step_m=2*math.pi*6378137*math.cos(r)/(256*n)))
catalog=dict(purpose='raw-gis-discovery',max_download_bytes=8*2**20,max_asset_bytes=2*2**20,
             assets=[dict(id=s['id'],url=s['url']) for s in samples])
for name,data in [('catalog.json',catalog),('PREFLIGHT.json',dict(config=cfg,samples=samples,
        scope='Five isolated DEM5A tiles, not a complete footprint or admission',
        limits=dict(memory_bytes=32*2**30,cpu_count=4,min_free_bytes=64*2**30,output_bytes=16*2**20,worker_seconds=240,owner_seconds=300),
        no_fallback=True,mask_round_held=True,terrain_attempts=0,layouts=0))]:
    with (parent/name).open('x',encoding='utf-8') as f:json.dump(data,f,indent=2)
metadata=root/cfg['metadata'];manifest=json.loads((metadata/'manifest.json').read_text(encoding='utf-8'))
archive=metadata/'raw_gis_assets.zip'
assert hashlib.sha256(archive.read_bytes()).hexdigest()==manifest['archive_sha256']
public=root/cfg['public_metadata'];public.mkdir();rows=[]
with zipfile.ZipFile(archive) as z:
    for asset in manifest['assets']:
        raw=z.read(asset['member']);assert hashlib.sha256(raw).hexdigest()==asset['sha256']
        dest=public/(asset['id']+'.html')
        with dest.open('xb') as f:f.write(raw)
        rows.append(dict(path=dest.relative_to(root).as_posix(),sha256=asset['sha256'],url=asset['url']))
with (public/'INDEX.json').open('x',encoding='utf-8') as f:json.dump(dict(files=rows,archive_sha256=manifest['archive_sha256']),f,indent=2)
print(json.dumps(dict(samples=samples,verified_public_copies=len(rows))))
