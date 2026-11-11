"""Select public LINZ sheet metadata around approved NZ footprints.
The inferred regular sheet grid is only a discovery accelerator. Each returned
STAC item's actual geometry and checksum must be checked before raster reading.
"""
from pathlib import Path
import json,math
from urllib.parse import urljoin
from pyproj import Transformer
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
OUT=B/'district_linz_plan_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir()
base='https://nz-elevation.s3.ap-southeast-2.amazonaws.com/new-zealand/new-zealand/dem_1m/2193/'
prior=B/'district_secondary_metadata_20261110/out'
catalog=read(prior/'linz_national/linz_national_https/response.bin');first=read(prior/'linz_first_item/linz_first_item_https/response.bin')
assert first['id']=='AS21'
to_nz=Transformer.from_crs(4326,2193,always_xy=True)
xy=[to_nz.transform(*p) for p in first['geometry']['coordinates'][0]]
x0=round(min(p[0] for p in xy)/100)*100;y0=round(max(p[1] for p in xy)/100)*100
width=round((max(p[0] for p in xy)-min(p[0] for p in xy))/100)*100
height=round((max(p[1] for p in xy)-min(p[1] for p in xy))/100)*100
assert (width,height)==(24000,36000),(width,height)
alphabet='ABCDEFGHJKLMNPQRSTUVWXYZ'
def row_number(s):return alphabet.index(s[0])*len(alphabet)+alphabet.index(s[1])
origin=row_number('AS');rows=[r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows'] if r['provider'].startswith('LINZ')]
targets={}
for row in rows:
    lat,lon=row['centre_latlon'];cx,cy=to_nz.transform(lon,lat);half=(row['approved_half_km'] or (40 if row['bank'].startswith('small-') else 20))*1300
    targets[row['id']]=[cx-half,cy-half,cx+half,cy+half]
requests=[]
for link in catalog['links']:
    if link['rel']!='item':continue
    name=Path(link['href']).stem;r=row_number(name[:2])-origin;c=int(name[2:])-21
    bbox=[x0+c*width,y0-(r+1)*height,x0+(c+1)*width,y0-r*height]
    # One sheet of extra metadata on all sides protects the inferred grid selection.
    intersects=[key for key,t in targets.items() if bbox[0]-width<t[2] and bbox[2]+width>t[0] and bbox[1]-height<t[3] and bbox[3]+height>t[1]]
    if intersects:requests.append(dict(id=name,url=urljoin(base,link['href']),expected_sha256=link['file:checksum'][4:],possible_sources=intersects,inferred_bbox_nztm=bbox))
plan=dict(campaign='ChatGPT/world_model/evidence/LP_R04_20261025/district_linz_metadata_20261110',worker_seconds=1400,requests=requests,inferred_grid=dict(origin_sheet='AS21',west=x0,north=y0,width=width,height=height),targets=targets,rule='Metadata geometry and hashes must be verified; inferred grid is not evidence of native coverage.')
(OUT/'PLAN.json').write_text(json.dumps(plan,indent=2),encoding='utf-8')
