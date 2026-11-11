"""Bind approved Uruguay windows to the retained official 2.5 m native index.
Avoid a monolithic native mosaic by keeping independent original tile reads.
"""
from pathlib import Path
import hashlib,json,zipfile,math
from pyproj import Transformer
from rasterio.warp import transform_bounds
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025';OUT=B/'district_uruguay_cog_plan_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));mp=B/'national_gis_index_20261031/manifest.json';meta=read(mp);archive=mp.with_name('raw_gis_assets.zip')
with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==meta['archive_sha256']
binding=next(a for a in meta['assets'] if a['id']=='national_dtm_index')
with zipfile.ZipFile(archive) as z:raw=z.read(binding['member'])
assert hashlib.sha256(raw).hexdigest()==binding['sha256'];features=json.loads(raw)['features'];rows={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']}
extra=dict(id='uruguay_lomadas_expanded',bank='A1',provider='URUY national MDT',centre_latlon=[-33.25,-56.5],approved_half_km=25,authority='Approved LP roster permits anchor expansion; measured single-use shortfall 853.803125 km2.')
rows[extra['id']]=extra
def points(x):
    if len(x)==2 and all(isinstance(v,(int,float)) for v in x):yield x
    else:
        for v in x:yield from points(v)
for ident in ['uruguay_litoral','banados_del_este','uruguay_lomadas_expanded']:
    row=rows[ident];lat,lon=row['centre_latlon'];epsg=32700+int((lon+180)//6)+1;cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lon,lat);h=row['approved_half_km']*1300;bb=transform_bounds(epsg,4326,cx-h,cy-h,cx+h,cy+h,densify_pts=101);assets=[]
    for f in features:
        xy=list(points(f['geometry']['coordinates']));west,south,east,north=min(p[0] for p in xy),min(p[1] for p in xy),max(p[0] for p in xy),max(p[1] for p in xy)
        if west<bb[2] and east>bb[0] and south<bb[3] and north>bb[1]:
            props=f['properties'];assets.append(dict(url=props['mdt_geotiff'],tile_id=props['nombre_hoja'],source_index_feature=f,index_sha256=binding['sha256']))
    assert 0<len(assets)<1000
    assets.sort(key=lambda a:a['tile_id']);name='district_'+ident+'_20261110'
    plan=dict(campaign='ChatGPT/world_model/evidence/LP_R04_20261025/'+name,worker_seconds=900,ids=[ident],assets={ident:assets},actual_providers={ident:'Uruguay IDE national photogrammetric bare-earth MDT 2.5 m, Point registration, EPSG:5382, EGM2008 lineage retained'},additional_approved_rows={extra['id']:extra},source_index_sha256=binding['sha256'],bbox_wgs84=bb)
    (OUT/(ident+'.PLAN.json')).write_text(json.dumps(plan,indent=2),encoding='utf-8');print(ident,len(assets))
