"""Changed imagery delivery after partial PNG transfers exhausted their cap.

Reuse exact registered windows and named-year layers, but JPEG source images
and smaller overviews reduce transfer size. No elevation compression/change.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse, hashlib, json, time
from PIL import Image
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True)
out=ap.parse_args().out; out.mkdir(); rows=[]; todo=[]; deadline=time.monotonic()+125
grids=[r for r in read(B/'spain_metadata_capacity_20261111/out/REPORT.json')['results'] if r.get('numeric_readback')]
for source in grids:
    name=source['id'].removesuffix('_30km'); layer='PNOA2013' if name=='campina_cordoba' else 'PNOA2016'
    todo.append(dict(id=name+'_overview',source=name,layer=layer,bounds_utm=source['requested_bounds'],size=1500,sampling_m=20))
for iy in range(3):
    for source in grids:
        name=source['id'].removesuffix('_30km'); l,b,r,t=source['requested_bounds']; layer='PNOA2013' if name=='campina_cordoba' else 'PNOA2016'
        for ix in range(3):
            todo.append(dict(id=f'{name}_r{iy}_c{ix}',source=name,layer=layer,
                bounds_utm=[l+10000*ix,t-10000*(iy+1),l+10000*(ix+1),t-10000*iy],size=2000,sampling_m=5))
for tile in todo:
    if time.monotonic()+11>deadline: break
    row=dict(tile); rows.append(row)
    params=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',SRS='EPSG:25830',BBOX=','.join(map(str,tile['bounds_utm'])),
        WIDTH=tile['size'],HEIGHT=tile['size'],LAYERS=tile['layer'],STYLES='',FORMAT='image/jpeg')
    row['url']='https://www.ign.es/wms/pnoa-historico?'+urlencode(params)
    try:
        with verified_windows_response(row['url'],4_000_000,out/tile['id'],request_seconds=10): pass
        p=out/tile['id']/'response.bin'
        with Image.open(p) as im:
            assert im.size==(tile['size'],tile['size']) and im.format=='JPEG'; im.verify()
        row.update(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),crs='EPSG:25830')
    except Exception as exc: row['failure']=repr(exc)
    (out/(tile['id']+'.json')).write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
    print(tile['id'],row.get('bytes'),row.get('failure'),flush=True)
report=dict(results=rows,unattempted=[x['id'] for x in todo if x['id'] not in {r['id'] for r in rows}],layouts=0,
    attribution='PNOA2013 / PNOA2016, IGN/CNIG and contributing administrations; CC BY 4.0 scne.es.',
    limitations='Requested 5 m sampling is not native image resolution. JPEG can alter individual colour values; masks use conservative coherent flags and visual review, not calibrated pixel classification.')
(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
