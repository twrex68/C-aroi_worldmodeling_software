"""Prepare fixed-source metadata requests using existing raw-GIS acquisition.
REUSE CHECK: source_subset_readback_20261110 computes the 404-point support
envelope with pyproj; c1_etopo_windows_v6 supplies all network and byte guards.
"""
from pathlib import Path
import json, math
from urllib.parse import urlencode
import numpy as np
from pyproj import CRS,Transformer
root=Path(__file__).resolve().parents[4];parent=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=parent/'ea_catalogue_20261110';out.mkdir()
local=CRS.from_proj4('+proj=aeqd +lat_0=50.8 +lon_0=-3.8 +datum=WGS84 +units=m +no_defs')
t=Transformer.from_crs(local,27700,always_xy=True)
xy=[t.transform(x,y) for q in np.linspace(-27000,27000,101) for x,y in [(q,-27000),(q,27000),(-27000,q),(27000,q)]]
bbox=[math.floor(min(p[0] for p in xy)/8)*8,math.floor(min(p[1] for p in xy)/8)*8,
      math.ceil(max(p[0] for p in xy)/8)*8,math.ceil(max(p[1] for p in xy)/8)*8]
coverage='13787b9a-26a4-4775-8523-806d13af58fc__Lidar_Composite_Elevation_DTM_1m'
wcs='https://environment.data.gov.uk/spatialdata/lidar-composite-digital-terrain-model-dtm-1m/wcs'
wfs='https://environment.data.gov.uk/spatialdata/survey-index-files/wfs'
assets=[dict(id='dtm_description',url=wcs+'?'+urlencode(dict(service='WCS',version='2.0.1',request='DescribeCoverage',coverageId=coverage))),
 dict(id='survey_footprints',url=wfs+'?'+urlencode(dict(service='WFS',version='2.0.0',request='GetFeature',
 typeNames='dataset-9f0fa3fc-a860-4729-adc9-47fe53f658d0:LIDAR_Composite_1m_DTM_2022_extents',
 bbox=','.join(map(str,bbox))+',EPSG:27700',srsName='EPSG:27700',outputFormat='application/json',count=2000)))]
for name,obj in [('catalog.json',dict(purpose='raw-gis-discovery',max_download_bytes=32*2**20,max_asset_bytes=24*2**20,assets=assets)),
 ('GEOMETRY.json',dict(centre_wgs84=[50.8,-3.8],epsg=27700,bbox_54km_m=bbox,boundary_samples=404,
 source_axis_envelope_m=[bbox[2]-bbox[0],bbox[3]-bbox[1]],transform_description=t.description,
 transform_accuracy_m=t.accuracy,footprint_moved=False,qualified=False))]:
 with (out/name).open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2)
print(json.dumps(bbox))
