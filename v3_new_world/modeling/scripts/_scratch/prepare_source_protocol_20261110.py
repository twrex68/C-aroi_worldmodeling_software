"""Prepare the approved Polish centre sample and its fixed-support catalogue.
REUSE CHECK: prepare_wcs_metadata_20261110 supplies the 404-point envelope;
prepare_wcs_probe_20261110 supplies paired native/delivery requests. Axes and
coverage names here are from the retained Polish WCS/WFS descriptions.
"""
from pathlib import Path
import json
from urllib.parse import urlencode
import numpy as np
from pyproj import CRS,Transformer
root=Path(__file__).resolve().parents[4];parent=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=parent/'pl_sample_catalogue_20261110';out.mkdir()
local=CRS.from_proj4('+proj=aeqd +lat_0=53 +lon_0=19.5 +datum=WGS84 +units=m +no_defs')
t=Transformer.from_crs(local,4326,always_xy=True)
xy=[t.transform(x,y) for q in np.linspace(-27000,27000,101) for x,y in [(q,-27000),(q,27000),(-27000,q),(27000,q)]]
bbox=[min(p[0] for p in xy),min(p[1] for p in xy),max(p[0] for p in xy),max(p[1] for p in xy)]
cx,cy=Transformer.from_crs(4326,2180,always_xy=True).transform(19.5,53);cx=round(cx/8)*8;cy=round(cy/8)*8
wcs='https://mapy.geoportal.gov.pl/wss/service/PZGIK/NMT/GRID1/WCS/DigitalTerrainModelFormatTIFF'
args=[('service','WCS'),('version','2.0.1'),('request','GetCoverage'),('coverageId','DTM_PL-KRON86-NH_TIFF'),
      ('format','image/tiff'),('subset',f'x({cx-256},{cx+256})'),('subset',f'y({cy-256},{cy+256})')]
assets=[dict(id='native_1m',url=wcs+'?'+urlencode(args)),dict(id='delivery_8m',url=wcs+'?'+urlencode(args+[
    ('scaleFactor','0.125'),('interpolation','http://www.opengis.net/def/interpolation/OGC/1/linear')]))]
wfs='https://mapy.geoportal.gov.pl/wss/service/PZGIK/NumerycznyModelTerenuKRON86/WFS/Skorowidze'
years=[2000]+list(range(2004,2020))
query=dict(service='WFS',version='2.0.0',request='GetFeature',typeNames=','.join('gugik:SkorowidzNMT'+str(y) for y in years),
    bbox=','.join(str(bbox[i]) for i in (1,0,3,2))+',urn:ogc:def:crs:EPSG::4326',count=5000)
assets.append(dict(id='source_footprints',url=wfs+'?'+urlencode(query)))
for name,obj in [('catalog.json',dict(purpose='raw-gis-discovery',max_download_bytes=32*2**20,max_asset_bytes=16*2**20,assets=assets)),
    ('GEOMETRY.json',dict(centre_wgs84=[53,19.5],sample_bounds_epsg2180=[cx-256,cy-256,cx+256,cy+256],
        boundary_samples=404,bbox_54km_crs84=bbox,coverage='DTM_PL-KRON86-NH_TIFF',axis_labels=['y','x'],
        vertical_datum='PL-KRON86-NH',native_step_m=1,delivery_step_m=8,qualified=False,footprint_moved=False))]:
    with (out/name).open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2)
print(json.dumps(dict(sample_bounds=[cx-256,cy-256,cx+256,cy+256],bbox_crs84=bbox)))
