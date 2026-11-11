"""Fresh lightweight metadata requests on unchanged approved footprints."""
from pathlib import Path
import json,math
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
rows=json.loads((B/'district_inventory_20261110/out/INVENTORY.json').read_text())['rows']
OUT=B/'district_followup_plan_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir()
requests=[]
failed={'texas_blackland','north_cascades','sierra_western_slope','puerto_rico_karst','marthas_vineyard','afognak'}
for r in rows:
    lat,lon=r['centre_latlon'];h=(r['approved_half_km'] or (40 if r['bank'].startswith('small-') else 20))*1.3
    bbox=[lon-h/(111.32*math.cos(math.radians(lat))),lat-h/111.1,lon+h/(111.32*math.cos(math.radians(lat))),lat+h/111.1]
    box=','.join(map(str,bbox));p=r['provider'].split()[0]
    if r['id'] in failed:
        q=dict(geometry=box,geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',where='Category=1 AND LowPS<25',outFields='OBJECTID,Name,URL,LowPS,DEM_Type,VerticalDatum,AcquisitionDate,StartDate,EndDate',returnGeometry='false',f='json')
        url='https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/query?'+urlencode(q)
    elif p in ('NPI','LMI'):
        url='https://stac.pgc.umn.edu/api/v1/search?'+urlencode(dict(collections='arcticdem-mosaics-v4.1-2m',bbox=box,limit=100))
    elif p=='DEMNAS':
        q=dict(geometry=box,geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',where='Category=1',outFields='OBJECTID,Name,LowPS,HighPS',returnGeometry='false',f='json')
        url='https://geoservices.big.go.id/raster/rest/services/DEMNAS/DEM_Indonesia/ImageServer/query?'+urlencode(q)
    else:continue
    requests.append(dict(id=r['id'],url=url,bank=r['bank'],catalogue_bbox=bbox,proposed_provider=r['provider']))
for ident,url in [
 ('canada_hrdem_2m','https://datacube.services.geo.ca/stac/api/collections/hrdem-mosaic-2m/items?limit=100'),
 ('gsj_grid_spec','https://gsj-seamless.jp/labs/datapng/gridpngtile.html'),
 ('ahn_root','https://ahn.arcgisonline.nl/ahnviewer/'),
 ('norway_service','https://hoydedata.no/arcgis/rest/services/DTM/ImageServer?f=json')]:requests.append(dict(id=ident,url=url))
plan=dict(campaign='ChatGPT/world_model/evidence/LP_R04_20261025/district_followup_metadata_20261110',worker_seconds=1600,requests=requests)
(OUT/'PLAN.json').write_text(json.dumps(plan,indent=2),encoding='utf-8')
