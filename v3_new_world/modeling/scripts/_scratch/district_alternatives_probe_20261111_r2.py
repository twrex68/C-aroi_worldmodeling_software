"""Official UKCEH native witness and DEMNAS download preparation.
REUSE: retained roster, r6 UTM frame and r1 bounded native witness.
This probe performs no height conversion and creates no admitted sample.
"""
from pathlib import Path
import os,json,hashlib,traceback
os.environ['GDAL_CURL_CA_BUNDLE']='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem'
os.environ['PROJ_CURL_CA_BUNDLE']=os.environ['GDAL_CURL_CA_BUNDLE']
import numpy as np
import rasterio
from rasterio.windows import Window
from pyproj import Transformer
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_alternatives_probe_r2_20261111/out';O.mkdir();W=O.with_name('work');W.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
rows={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']}
url='https://catalogue.ceh.ac.uk/datastore/eidchub/34443359-64c0-4909-9f27-bb5d47f1153f/merged_engwal_dtm.tif'
record=dict(probe_only=True,url=url)
try:
 with rasterio.Env(GDAL_CACHEMAX=64*2**20,GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='30',GDAL_HTTP_CONNECTTIMEOUT='10',GDAL_HTTP_MAX_RETRY='0'):
  with rasterio.open('/vsicurl/'+url) as src:
   lat,lon=rows['england_lake_district']['centre_latlon'];cx,cy=Transformer.from_crs(4326,src.crs,always_xy=True).transform(lon,lat);y,x=src.index(cx,cy)
   assert 32<=x<src.width-32 and 32<=y<src.height-32
   a=src.read(1,window=Window(x-32,y-32,64,64),masked=True)
   record.update(crs=src.crs.to_wkt(),dtype=src.dtypes[0],res=src.res,nodata=src.nodata,scales=src.scales,offsets=src.offsets,units=src.units,tags=src.tags(),band_tags=src.tags(1),overviews=src.overviews(1),valid_cells=int(a.count()),minimum=float(a.min()),maximum=float(a.max()))
   np.savez_compressed(O/'england_native_witness.npz',height=a.data,valid=~np.ma.getmaskarray(a));record['native_witness_sha256']=hashlib.sha256((O/'england_native_witness.npz').read_bytes()).hexdigest()
except Exception as e:record['failure']=repr(e);(W/'england_failure.txt').write_text(traceback.format_exc(),encoding='utf-8')
(O/'REPORT.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
gridpath=B/'district_alternatives_metadata_r6_20261111/out/demnas_grid/demnas_grid_https/response.bin'
grid=read(gridpath);tiles=[]
for f in grid['features']:
 assert f['geometry']['type']=='Polygon'
 coords=np.array(f['geometry']['coordinates'][0]);tiles.append((coords[:,0].min(),coords[:,1].min(),coords[:,0].max(),coords[:,1].max(),f['properties']))
ids=['papua_mamberamo_hills','papua_central_highlands','kalimantan_schwaner','kalimantan_meratus','sumatra_barisan','sumatra_riau_lowland','west_java_priangan','central_sulawesi','west_timor']
requests=[];features=[]
for ident in ids:
 row=rows[ident];lat,lon=row['centre_latlon'];epsg=(32600 if lat>=0 else 32700)+int((lon+180)//6)+1
 h=round(row['approved_half_km']*1300/25)*25;assert h==32500
 cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lon,lat);cx,cy=round(cx/25)*25,round(cy/25)*25
 tr=Transformer.from_crs(epsg,4326,always_xy=True);xs=np.linspace(cx-h,cx+h,65);ys=np.linspace(cy-h,cy+h,65)
 ring=[tr.transform(x,cy-h) for x in xs]+[tr.transform(cx+h,y) for y in ys[1:]]+[tr.transform(x,cy+h) for x in xs[-2::-1]]+[tr.transform(cx-h,y) for y in ys[-2::-1]]
 ring=np.array(ring);bb=[ring[:,0].min(),ring[:,1].min(),ring[:,0].max(),ring[:,1].max()]
 selected=[p for x0,y0,x1,y1,p in tiles if x1>bb[0] and x0<bb[2] and y1>bb[1] and y0<bb[3]]
 filenames=sorted({'DEMNAS_'+str(p['NAMOBJ'])+'_v1.0.tif' for p in selected});assert filenames
 requests.append(dict(id=ident,bank=row['bank'],centre_latlon=row['centre_latlon'],epsg=epsg,bounds_utm=[cx-h,cy-h,cx+h,cy+h],bbox_wgs84=bb,filenames=filenames))
 features.append(dict(type='Feature',properties=dict(id=ident,bank=row['bank'],context_half_km=32.5),geometry=dict(type='Polygon',coordinates=[ring.tolist()])))
plan=dict(status='LOGIN_REQUIRED_NO_NUMERIC_DOWNLOAD',grid_sha256=hashlib.sha256(gridpath.read_bytes()).hexdigest(),selection='Conservative intersection of published tile rectangles with densified AOI bounding boxes; edge extras are possible. No footprint move.',source='https://sibatnas.big.go.id/main/demnas.json',portal='https://sibatnas.big.go.id/main/',requests=requests,distinct_filenames=sorted({f for r in requests for f in r['filenames']}))
(O/'DEMNAS_DOWNLOAD_PLAN.json').write_text(json.dumps(plan,indent=2),encoding='utf-8')
(O/'DEMNAS_APPROVED_CONTEXTS.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features),indent=2),encoding='utf-8')
(O/'DEMNAS_FILENAMES.txt').write_text('\n'.join(plan['distinct_filenames'])+'\n',encoding='utf-8')
print(json.dumps(dict(england=record,demnas_windows=len(requests),distinct_tiles=len(plan['distinct_filenames']))))
