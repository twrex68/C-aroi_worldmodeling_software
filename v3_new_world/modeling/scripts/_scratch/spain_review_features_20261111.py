"""Bounded official land-cover, water and road evidence, with pagination flags.

REUSE CHECK: existing feature acquisition and verified HTTPS transport. Only
advertised collection identifiers from the saved catalogue are requested.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse, hashlib, json, time
from rasterio.warp import transform_bounds
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True)
out=ap.parse_args().out; out.mkdir(); rows=[]; deadline=time.monotonic()+65
catalog=read(B/'spain_review_context_20261111/out/feature_catalogue/response.bin')
ids={c['id'] for c in catalog['collections']}
grids=[r for r in read(B/'spain_metadata_capacity_20261111/out/REPORT.json')['results'] if r.get('numeric_readback')]
for collection in ['landcoverunit','standingwater','wetland','roadlink']:
    assert collection in ids
    for source in grids:
        if time.monotonic()+10>deadline: break
        name=source['id'].removesuffix('_30km')
        bounds=transform_bounds('EPSG:25830','EPSG:4326',*source['requested_bounds'],densify_pts=21)
        row=dict(id=name+'_'+collection,source=name,collection=collection,bbox_lonlat=bounds); rows.append(row)
        row['url']='https://api-features.idee.es/collections/'+collection+'/items?'+urlencode(dict(f='json',bbox=','.join(map(str,bounds)),limit=2000))
        try:
            with verified_windows_response(row['url'],12_000_000,out/row['id'],request_seconds=9): pass
            p=out/row['id']/'response.bin'; data=read(p); features=data['features']
            nextlinks=[l['href'] for l in data.get('links',[]) if l.get('rel')=='next']
            row.update(path=str(p.relative_to(R)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size,
                count=len(features),number_matched=data.get('numberMatched'),next_links=nextlinks,
                complete=not nextlinks and data.get('numberMatched',len(features))==len(features),
                sample_properties=[f['properties'] for f in features[:2]])
        except Exception as exc: row['failure']=repr(exc)
        (out/(row['id']+'.json')).write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
        print(row['id'],row.get('count'),row.get('failure'),flush=True)
report=dict(results=rows,layouts=0,newly_admitted_area_km2=0,
    limitations='Feature completeness is reported per collection. Incomplete collections support positive exclusion only, not absence claims. Dates and aerial screening remain required.')
(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
