"""Prepare fixed-envelope WCS delivery and a one-tile cost/coverage trial.
REUSE CHECK: prepare_wcs_acquisition_retry_20261110 tiles fixed geometry;
c1_etopo_windows_v7 supplies unchanged byte/time/recovery guards and opt-in pacing.
"""
from pathlib import Path
import json,math
from urllib.parse import urlencode
import numpy as np
from pyproj import CRS,Transformer
root=Path(__file__).resolve().parents[4];parent=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
local=CRS.from_proj4('+proj=aeqd +lat_0=53 +lon_0=19.5 +datum=WGS84 +units=m +no_defs')
t=Transformer.from_crs(local,2180,always_xy=True)
xy=[t.transform(x,y) for q in np.linspace(-27000,27000,101) for x,y in [(q,-27000),(q,27000),(-27000,q),(27000,q)]]
b=[math.floor(min(p[0] for p in xy)/8)*8,math.floor(min(p[1] for p in xy)/8)*8,
   math.ceil(max(p[0] for p in xy)/8)*8,math.ceil(max(p[1] for p in xy)/8)*8]
width=(b[2]-b[0])//8;height=(b[3]-b[1])//8
xs=[b[0]+8*(width*i//6) for i in range(7)];ys=[b[1]+8*(height*i//6) for i in range(7)]
base='https://mapy.geoportal.gov.pl/wss/service/PZGIK/NMT/GRID1/WCS/DigitalTerrainModelFormatTIFF'
assets=[];tiles=[]
for iy,(lo,hi) in enumerate(zip(ys[:-1],ys[1:])):
    for ix,(left,right) in enumerate(zip(xs[:-1],xs[1:])):
        ident=f'dtm_{iy}_{ix}';shape=[(hi-lo)//8,(right-left)//8]
        assert shape[0]*shape[1]<20_000_000
        args=[('service','WCS'),('version','2.0.1'),('request','GetCoverage'),('coverageId','DTM_PL-KRON86-NH_TIFF'),
              ('format','image/tiff'),('subset',f'x({left},{right})'),('subset',f'y({lo},{hi})'),
              ('scaleFactor','0.125'),('interpolation','AVERAGE')]
        assets.append(dict(id=ident,url=base+'?'+urlencode(args)))
        tiles.append(dict(id=ident,bounds=[left,lo,right,hi],shape=shape,expected_data_bytes=shape[0]*shape[1]*4))
assert width*height<80_000_000
plan=dict(centre_wgs84=[53,19.5],bbox_54km_m=b,boundary_samples=404,epsg=2180,strips=tiles,
    native_step_m=1,delivery_step_m=8,vertical_datum='PL-KRON86-NH',footprint_moved=False,eligible=False,
    trial='One approximately 9 km rectangle; measure actual service acceptance, cost and coverage before full transfer',
    limits='Unchanged 20M cells per member, 80M mosaic, 30 s request timeout; no automatic retry',
    metadata_limits=['WCS radiance unit label conflicts with elevation dataset meaning','Selected WCS source lineage and filtering unqualified'],
    full_expected_cells=width*height,full_expected_data_bytes=width*height*4)
for name,subset in [('pl_delivery_trial_20261110',assets[:1]),('pl_delivery_plan_20261110',assets)]:
    out=parent/name;out.mkdir()
    for filename,obj in [('catalog.json',dict(purpose='raw-gis-discovery',max_download_bytes=384*2**20,max_asset_bytes=16*2**20,assets=subset)),('PREFLIGHT.json',plan)]:
        with (out/filename).open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2)
print(json.dumps(dict(bbox=b,total_cells=width*height,trial=tiles[0])))
