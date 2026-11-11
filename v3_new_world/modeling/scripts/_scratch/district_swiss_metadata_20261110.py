"""Retain paginated official Swiss 2 m tile identities for approved footprints."""
from pathlib import Path
import json,hashlib,math,time,traceback
from urllib.parse import urlencode,urlsplit
from rasterio.warp import transform_bounds
from pyproj import Transformer
from c1_etopo_windows_v10 import verified_windows_response
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025';OUT=B/'district_swiss_metadata_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));rows=[r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows'] if r['provider']=='SWISS'];results=[];deadline=time.monotonic()+800;groups={}
for row in rows:
    ident=row['id'];result=dict(id=ident,pages=[])
    try:
        lat,lon=row['centre_latlon'];epsg=32600+int((lon+180)//6)+1;cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lon,lat);h=row['approved_half_km']*1300
        bbox=transform_bounds(epsg,4326,cx-h,cy-h,cx+h,cy+h,densify_pts=21)
        url='https://data.geo.admin.ch/api/stac/v1/collections/ch.swisstopo.swissalti3d/items?'+urlencode(dict(bbox=','.join(map(str,bbox)),limit=1000));features=[];seen=set()
        while url:
            assert url not in seen and urlsplit(url).hostname=='data.geo.admin.ch';seen.add(url);assert len(seen)<=100
            if time.monotonic()+40>deadline:raise TimeoutError('Metadata allocation elapsed')
            p=OUT/f'{ident}_{len(seen)}'
            with verified_windows_response(url,16*2**20,p) as f:raw=f.read(16*2**20)
            j=json.loads(raw);assert j['type']=='FeatureCollection';features+=j['features'];result['pages'].append(dict(path=str((p/'response.bin').relative_to(ROOT)),sha256=hashlib.sha256(raw).hexdigest(),features=len(j['features'])))
            links=[l['href'] for l in j['links'] if l.get('rel')=='next'];assert len(links)<=1;url=links[0] if links else None
        tiles={}
        for f in sorted(features,key=lambda f:f['properties']['datetime']):
            for name,a in f['assets'].items():
                if name.endswith('_2_2056_5728.tif') and a.get('gsd')==2:
                    key=f['id'].split('_')[-1];tiles[key]=dict(url=a['href'],asset=a,stac_id=f['id'],properties=f['properties'],bbox=f['bbox'])
        def distance(a):
            bb=a['bbox'];return ((bb[0]+bb[2])/2-lon)**2*math.cos(math.radians(lat))**2+((bb[1]+bb[3])/2-lat)**2
        assets=sorted(tiles.values(),key=distance)
        for k in range(0,len(assets),800):groups.setdefault(k//800,{})[ident]=assets[k:k+800]
        result.update(status='COMPLETE_CATALOGUE',returned_features=len(features),unique_latest_2m_tiles=len(assets),bbox=bbox,vertical_datum='LN02 EPSG:5728',native_crs='LV95 EPSG:2056',source='swissALTI3D 2 m; latest published epoch per 1 km tile; acquisition mode still needs per-tile qualification')
    except Exception as exc:result.update(status='FAILED_OR_PARTIAL',failure=str(exc))
    (OUT/(ident+'.CATALOGUE.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');results.append(result)
for part,assets in groups.items():
    plan=dict(campaign=f'ChatGPT/world_model/evidence/LP_R04_20261025/district_swiss_cog_p{part}_20261110',worker_seconds=1800,ids=list(assets),assets=assets,actual_providers={i:'swisstopo swissALTI3D 2 m LV95/LN02; source lidar/stereo lineage pending' for i in assets},part=part,rule='All parts retain the same footprint. Parts and different epochs are not additional sources.')
    (OUT/f'PLAN_{part}.json').write_text(json.dumps(plan,indent=2),encoding='utf-8')
(OUT/'REPORT.json').write_text(json.dumps(dict(results=results,parts=len(groups),layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
