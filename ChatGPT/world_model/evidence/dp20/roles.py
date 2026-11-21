"""Fetch independent structure and water feature evidence intersecting the authorized contexts."""
import argparse
import hashlib
import json
from pathlib import Path
import ssl
import traceback
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import certifi
from rasterio.crs import CRS
from rasterio.warp import transform_bounds

LAYERS = {
    'ruby_humboldt': (40.4,-115.3,'https://services.arcgis.com/v01gqwM5QqNysAAi/ArcGIS/rest/services/USGS_Quaternary_Fault_and_Fold_Database/FeatureServer/5','esriGeometryPolyline'),
    'wisconsin_lakes': (46.,-89.5,'https://dnrmaps.wi.gov/arcgis2/rest/services/TS_AGOL_STAGING_SERVICES/EN_AGOL_STAGING_SurfaceWater_WTM/MapServer/1','esriGeometryPolygon'),
}


def acquire(folder, target):
    lat,lon,layer,kind=LAYERS[target]
    projected=CRS.from_string(f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m')
    bbox=transform_bounds(projected,'EPSG:4326',-32500,-32500,32500,32500,densify_pts=41)
    receipt=[]

    def request(name, endpoint, query):
        url=layer+endpoint+'?'+urlencode(query)
        req=Request(url,headers={'User-Agent':'terrain-window-reader/1.0'})
        with urlopen(req,timeout=20,context=ssl.create_default_context(cafile=certifi.where())) as resp:
            raw=resp.read(6000001)
        if len(raw)>6000000:
            raise ValueError('6 MB per-response cap')
        if sum(item['bytes'] for item in receipt)+len(raw)>36000000:
            raise ValueError('36 MB per-layer cap')
        (folder/name).write_bytes(raw)
        receipt.append(dict(path=name,url=url,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
        (folder/'REQUESTS.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
        row=json.loads(raw)
        if 'error' in row:
            raise ValueError(str(row['error']))
        return row

    meta=request('LAYER.json','',dict(f='json'))
    assert meta['geometryType']==kind
    key=next(field['name'] for field in meta['fields'] if field['type']=='esriFieldTypeOID')
    q=dict(where='1=1',geometry=','.join(str(x) for x in bbox),geometryType='esriGeometryEnvelope',
           inSR=4326,spatialRel='esriSpatialRelIntersects',returnIdsOnly='true',f='json')
    ids=sorted(request('IDS.json','/query',q)['objectIds'])
    assert 0<len(ids)<=9000
    seen=set()
    for offset in range(0,len(ids),120):
        group=ids[offset:offset+120]
        page=request(f'FEATURES_{offset:04d}.json','/query',
                     dict(objectIds=','.join(map(str,group)),outFields='*',returnGeometry='true',
                          geometryPrecision=6,outSR=4326,f='json'))
        assert not page.get('exceededTransferLimit')
        got={f['attributes'][key] for f in page['features'] if f.get('geometry')}
        assert got==set(group) and not seen.intersection(got)
        seen.update(got)
    assert seen==set(ids)
    return dict(target=target,features=len(seen),layer=layer,name=meta['name'],
                geometry_type=kind,object_id_field=key,geographic_query_bbox=bbox,
                extent='Whole intersecting source features; clip to approved AEQD square for analysis.',
                selected_for='Scientific role screening; reservoir status, unmapped units and temporal uncertainty require review.',
                qualification=False,redistribution_terms='Review source metadata and terms before redistribution.')


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    for key in ('root','out','work'):
        parser.add_argument('--'+key,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir()
    args.work.mkdir()
    results={}
    for target in LAYERS:
        folder=args.out/target
        folder.mkdir()
        try:
            results[target]=acquire(folder,target)
        except Exception:
            error=traceback.format_exc()
            (folder/'FAILURE.txt').write_text(error,encoding='utf-8')
            results[target]=dict(error=error.splitlines()[-1])
        (args.out/'ROLES.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    raise SystemExit(int(any('error' in r for r in results.values())))
