"""Split the timed-out source requests without changing footprint or fidelity.
REUSE CHECK: prepare_wcs_acquisition_20261110 supplied the exact support and WCS
parameters. This one retry divides its strips; downloader limits stay unchanged.
"""
from pathlib import Path
import json
from urllib.parse import urlencode,parse_qsl,urlsplit
root=Path(__file__).resolve().parents[4];parent=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
prior=parent/'ea_acquisition_20261110';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
pre=read(prior/'PREFLIGHT.json');first=read(prior/'catalog.json')['assets'][0]['url'];u=urlsplit(first)
args=[(k,v) for k,v in parse_qsl(u.query) if k!='subset'];base=u.scheme+'://'+u.netloc+u.path
x0,y0,x1,y1=pre['geometry']['bbox_54km_m'];width=(x1-x0)//8;rows=(y1-y0)//8
xs=[x0+8*(width*i//8) for i in range(9)];ys=[y0+8*(rows*i//4) for i in range(5)]
assets=[];strips=[]
for iy,(lo,hi) in enumerate(zip(ys[:-1],ys[1:])):
 for ix,(left,right) in enumerate(zip(xs[:-1],xs[1:])):
    ident=f'dtm_{iy}_{ix}';shape=[(hi-lo)//8,(right-left)//8]
    assets.append(dict(id=ident,url=base+'?'+urlencode(args+[('subset',f'E({left},{right})'),('subset',f'N({lo},{hi})')])))
    strips.append(dict(id=ident,bounds=[left,lo,right,hi],shape=shape,expected_data_bytes=shape[0]*shape[1]*4))
pre.update(strips=strips,retry_basis='First 55 km by 14 km request timed out at 30 s before a payload was retained; split into 32 rectangles at identical 8 m spacing. Stop this route if retry fails.',wall_seconds=1200,limits='32 requests; unchanged 20M member / 80M mosaic guards; same fixed footprint')
out=parent/'ea_acquisition_20261110_r2';out.mkdir()
for name,obj in [('catalog.json',dict(purpose='raw-gis-discovery',max_download_bytes=256*2**20,max_asset_bytes=16*2**20,assets=assets)),('PREFLIGHT.json',pre)]:
 with (out/name).open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2)
