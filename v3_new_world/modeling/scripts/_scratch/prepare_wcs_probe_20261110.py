"""Small native/delivery comparison requests before the full source transfer.
REUSE CHECK: established raw-GIS catalogue format and fixed-envelope geometry.
No downloader or sampler is replaced; WCS coverage/axes came from DescribeCoverage.
"""
from pathlib import Path
import json
from urllib.parse import urlencode
from pyproj import Transformer
root=Path(__file__).resolve().parents[4];out=root/'ChatGPT/world_model/evidence/LP_R04_20261025/ea_probe_20261110';out.mkdir()
cx,cy=Transformer.from_crs(4326,27700,always_xy=True).transform(-3.8,50.8)
cx=round(cx/8)*8;cy=round(cy/8)*8
base='https://environment.data.gov.uk/spatialdata/lidar-composite-digital-terrain-model-dtm-1m/wcs'
common=[('service','WCS'),('version','2.0.1'),('request','GetCoverage'),('coverageId',
 '13787b9a-26a4-4775-8523-806d13af58fc__Lidar_Composite_Elevation_DTM_1m'),('format','image/tiff'),
 ('subset',f'E({cx-256},{cx+256})'),('subset',f'N({cy-256},{cy+256})')]
assets=[dict(id='native_1m',url=base+'?'+urlencode(common)),dict(id='delivery_8m',url=base+'?'+urlencode(common+[
 ('scaleFactor','0.125'),('interpolation','http://www.opengis.net/def/interpolation/OGC/1/linear')]))]
with (out/'catalog.json').open('x',encoding='utf-8') as f:json.dump(dict(purpose='raw-gis-discovery',max_download_bytes=16*2**20,max_asset_bytes=8*2**20,assets=assets),f,indent=2)
