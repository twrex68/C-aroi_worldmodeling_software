"""Bounded recovery screening; reuse official layers and reconcile exact IDs."""
from pathlib import Path
from urllib.parse import urlencode
import argparse, hashlib, json, sys, time
from rasterio.warp import transform_bounds
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir()
sys.stdout=(a.out/'stdout.txt').open('x',buffering=1);sys.stderr=(a.out/'stderr.txt').open('x',buffering=1)
deadline=time.monotonic()+210;receipts=[];results={}
bounds=[520575,6294875,572575,6346875]
wgs=transform_bounds(32721,4326,*bounds,densify_pts=21)
def fetch(name,url):
    assert time.monotonic()+25<deadline,'Bounded request deadline'
    with verified_windows_response(url,35000000,a.out/name,request_seconds=20):pass
    p=a.out/name/'response.bin';raw=p.read_bytes();j=json.loads(raw)
    receipts.append(dict(id=name,url=url,path=str(p.relative_to(R)),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
    assert 'error' not in j and not j.get('exceededTransferLimit',False)
    return j
arc='https://sit.mvot.gub.uy/arcgis/rest/services/04_MTERR/PRODUCCI%C3%93N/MapServer/2/query?'
try:
    q=read(B/'uruguay_final_features_reconcile_20261111/out/REPORT.json')
    old=read(R/q['reused_feature_path'])['features']
    old+=read(R/next(r for r in q['records'] if r['id']=='missing_landcover')['path'])['features']
    known={f['properties']['OBJECTID']:f for f in old}
    ids=fetch('landcover_ids',arc+urlencode(dict(where='1=1',geometry=','.join(map(str,bounds)),geometryType='esriGeometryEnvelope',inSR=32721,spatialRel='esriSpatialRelIntersects',returnIdsOnly='true',f='json')))['objectIds']
    assert len(ids)==len(set(ids));missing=sorted(set(ids)-known.keys())
    for start in range(0,len(missing),400):
        group=missing[start:start+400]
        doc=fetch('landcover_'+str(start),arc+urlencode(dict(objectIds=','.join(map(str,group)),outFields='OBJECTID,LABE_15,TEMA_15,CODE_15',returnGeometry='true',outSR=4326,f='geojson',maxAllowableOffset='.00002',geometryPrecision=6)))
        assert {f['properties']['OBJECTID'] for f in doc['features']}==set(group)
        known.update({f['properties']['OBJECTID']:f for f in doc['features']})
    rows=[known[i] for i in ids];assert all(f['geometry'] for f in rows)
    p=a.out/'landcover_complete.json';p.write_text(json.dumps(dict(type='FeatureCollection',features=rows)))
    results['landcover']=dict(complete=True,count=len(rows),reused_count=len(ids)-len(missing),path=str(p.relative_to(R)),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
except Exception as exc:results['landcover']=dict(complete=False,failure=repr(exc))
services={
 'hydro':('https://mapas.ide.uy/geoserver-vectorial/hidrografia/wfs',','.join('hidrografia:'+x for x in ('embalse_tajamar_a','agua_estancada_desconocida_a','lago_laguna_a','canal_l','canal_a','limite_obra_civil_l','limite_obra_civil_a'))),
 'urban_roads':('https://mapas.ide.uy/geoserver-vectorial/ideuy/wfs','ideuy:areas_urbanizadas_3,ideuy:ejes_viales_ide'),
 'rural_roads':('https://geoservicios.mtop.gub.uy/geoserver/caminerias_intendencias/wfs','caminerias_intendencias:v_camineria_durazno,caminerias_intendencias:v_camineria_tacuarembo')}
for name,(endpoint,names) in services.items():
    try:
        doc=fetch(name,endpoint+'?'+urlencode(dict(service='WFS',version='1.0.0',request='GetFeature',typeName=names,srsName='EPSG:4326',bbox=','.join(map(str,wgs))+',EPSG:4326',outputFormat='application/json',maxFeatures=10000)))
        assert len(doc['features'])==doc['totalFeatures']<10000
        assert len({f['id'] for f in doc['features']})==len(doc['features'])
        results[name]=dict(receipts[-1],complete=True,count=len(doc['features']))
    except Exception as exc:results[name]=dict(complete=False,failure=repr(exc))
    print(name,results[name].get('count'),results[name].get('failure'),flush=True)
(a.out/'REPORT.json').write_text(json.dumps(dict(bounds_utm=bounds,bbox_wgs84=wgs,results=results,receipts=receipts,complete=all(r['complete'] for r in results.values()),layouts=0),indent=2))
print(json.dumps(results),flush=True)
