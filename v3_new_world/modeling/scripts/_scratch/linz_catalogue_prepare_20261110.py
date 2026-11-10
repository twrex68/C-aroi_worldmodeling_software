"""Prepare the fixed Southland footprint and bounded source catalogue requests.
REUSE CHECK: c1_dem_anchors_v9 uses the same local AEQD definition; downloads
remain on c1_etopo_windows_v6 raw-GIS mode. This is request preparation only.
"""
from pathlib import Path
import json, math
from urllib.parse import urlencode
from pyproj import CRS, Transformer

root = Path(__file__).resolve().parents[4]
out = root / 'ChatGPT/world_model/evidence/LP_R04_20261025/linz_catalogue_20261110'
out.mkdir()
local = CRS.from_proj4('+proj=aeqd +lat_0=-46.1 +lon_0=168.6 +datum=WGS84 +units=m +no_defs')
t = Transformer.from_crs(local, 2193, always_xy=True)
edge = [-27000 + i * 540 for i in range(101)]
points = [(x, y) for v in edge for x, y in [(v, -27000), (v, 27000), (-27000, v), (27000, v)]]
xy = [t.transform(*p) for p in points]
# Outward alignment retains the full 54 km local support despite convergence.
bbox = [math.floor(min(p[0] for p in xy) / 8) * 8,
        math.floor(min(p[1] for p in xy) / 8) * 8,
        math.ceil(max(p[0] for p in xy) / 8) * 8,
        math.ceil(max(p[1] for p in xy) / 8) * 8]
center = t.transform(0, 0)
base = 'https://maps.es.govt.nz/image/rest/services/LiDAR/Southland_2021_2023_NZVD2016_DEM/ImageServer'
common = dict(geometry=','.join(map(str, bbox)), geometryType='esriGeometryEnvelope', inSR=2193,
              spatialRel='esriSpatialRelIntersects', f='json')
requests = [
 ('overview_footprints', dict(common, where='Category=2', outFields='OBJECTID,Name,Category,LowPS,HighPS,MinPS,MaxPS,DateCaptured', returnGeometry='true', outSR=2193)),
 ('native_ids', dict(common, where='Category=1', returnIdsOnly='true')),
 ('centre_native', dict(geometry=','.join(map(str, center)), geometryType='esriGeometryPoint', inSR=2193,
                       spatialRel='esriSpatialRelIntersects', where='Category=1',
                       outFields='OBJECTID,Name,Category,LowPS,HighPS,MinPS,MaxPS,DateCaptured', returnGeometry='true', outSR=2193, f='json'))]
catalog = dict(purpose='raw-gis-discovery', max_download_bytes=20*2**20, max_asset_bytes=8*2**20,
               assets=[dict(id=name, url=base+'/query?'+urlencode(q), reference_id='nz_southland_downs') for name,q in requests])
for name, value in [('catalog.json', catalog), ('FOOTPRINT.json', dict(centre_wgs84=[-46.1,168.6],
       centre_nztm=center, acquisition_support_km=54, qualification_view_km=50, collar_km=1.5,
       bbox_nztm=bbox, boundary_samples=404, service=base, held='exclusion masks and source eligibility'))]:
    (out/name).write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8')
print(json.dumps(dict(bbox_nztm=bbox, center_nztm=center)))
