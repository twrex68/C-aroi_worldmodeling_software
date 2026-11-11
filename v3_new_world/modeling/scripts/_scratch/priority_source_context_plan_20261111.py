"""Configure the existing raw importer for approved priority review contexts.
REUSE: qualification_context_20261110.py imagery URLs and registered bboxes.
No terrain acquisition, rendering or source admission occurs in this plan.
"""
from pathlib import Path
import json
from urllib.parse import urlencode
import rasterio
from rasterio.warp import transform_bounds
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'priority_source_plan_20261111';O.mkdir()
specs=[('uruguay_lomadas_expanded','district_uruguay_lomadas_expanded_20261110',[-33.25,-56.5]),('papua_mamberamo_hills','district_demnas_recovery_20261111',[-2.6,138.0]),('haiti_massif_de_la_selle','district_haiti_samples_20261111',[18.35,-72.1])]
assets=[];rows=[]
for ident,campaign,centre in specs:
 q=json.loads((B/campaign/'out'/(ident+'.READBACK.json')).read_text())
 with rasterio.open(R/q['grid']) as ds:bb=transform_bounds(ds.crs,4326,*ds.bounds,densify_pts=101)
 args=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',SRS='EPSG:4326',BBOX=','.join(map(str,bb)),WIDTH=2048,HEIGHT=2048,LAYERS='Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual',FORMAT='image/png',TRANSPARENT='TRUE',TIME='2000-12-01')
 assets.append(dict(id=ident+'_imagery',url='https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?'+urlencode(args),bbox_wgs84=list(bb),layer='NASA Landsat WELD 2000, 30 m source support',role='Historical scientific geographic image, not current land-cover certification'))
 rows.append(dict(id=ident,readback=str((B/campaign/'out'/(ident+'.READBACK.json')).relative_to(R)),grid=q['grid'],grid_sha256=q['grid_sha256'],centre_latlon=centre,bbox_wgs84=list(bb)))
service='https://geoservices.big.go.id/raster/rest/services/DEMNAS/DEM_Indonesia/ImageServer'
query=dict(f='json',where='1=1',geometry='137.5,-2.5,138.5,-2.25',geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',outFields='OBJECTID,Name,Category,LowPS,HighPS',returnGeometry='false',resultRecordCount=1000)
assets.append(dict(id='demnas_northern_catalogue',url=service+'/query?'+urlencode(query)))
assets.append(dict(id='demnas_service',url=service+'?f=pjson'))
for name,obj in [('contexts.json',dict(rows=rows,layouts_authorized=3)),('imagery.catalog.json',dict(purpose='raw-gis-discovery',max_download_bytes=60_000_000,max_asset_bytes=16_000_000,assets=assets[:3])),('diagnostic.catalog.json',dict(purpose='raw-gis-discovery',max_download_bytes=4_000_000,max_asset_bytes=2_000_000,assets=assets[3:]))]:
 with (O/name).open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2)
