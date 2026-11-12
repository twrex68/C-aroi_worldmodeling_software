"""Reuse registered 25 m masks and Uruguay exclusion buffers; no height edits.

Whole-feature boxes follow all 18 dated aerial tiles. Bright/dark flags exclude
uncertainty, not classify cover. The partial road catalogue proves presence only.
"""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from scipy.ndimage import distance_transform_edt, label
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True)
out=ap.parse_args().out; out.mkdir()
screen=read(B/'spain_review_screen_20261111/out/REPORT.json')
features=read(B/'spain_review_features_20261111/out/REPORT.json')['results']
features+=read(B/'spain_review_context_finish_20261111/out/REPORT.json')['road_results']
# Tile row/column, left/top/right/bottom fractions, explicit visual reason.
boxes={
 'campina_cordoba':[(0,c,0,0,1,1,'northern town/orchard mosaic held') for c in range(3)]+[(r,2,0,0,1,1,'eastern woody/works mosaic held') for r in (1,2)]+[
 (1,0,0,0,.55,.35,'road and settlement corridor'),(1,1,.35,.05,.7,.5,'town and industrial works'),
 (2,0,.82,.4,.98,.5,'panel-like works'),(2,1,.05,.45,.32,.7,'river settlement and works')],
 'campina_guadalete':[(0,0,0,0,1,1,'drained lowland and towns held'),(0,2,0,0,1,1,'woody dissected northeast held'),
 (2,0,0,0,1,1,'Jerez urban/airport context held'),(0,1,0,0,.5,1,'settlement and altered western strip'),
 (1,1,.6,0,1,.45,'woody northeast slope'),(1,1,0,.85,.65,1,'pond/settlement/orchard cluster'),
 (1,2,0,0,1,.25,'woody and linear settlement fringe'),(1,2,0,.25,.35,.65,'orchard and works mosaic'),
 (2,1,0,0,.5,1,'irrigation, racing and urban fringe'),(2,1,.5,.8,1,1,'southern woody/settlement fringe'),
 (2,2,.55,0,1,1,'river corridor, woodland and settlements'),(2,2,0,.22,.25,.45,'town and works')]
}
def buffer(x,m):
 return distance_transform_edt(~x,sampling=25)<=m if x.any() else np.zeros(x.shape,bool)
lines={'campina_cordoba':[(2,1,[(.32,0),(.27,.5),(.32,1)]),(1,1,[(0,0),(.35,.3),(.65,.7),(1,1)])],
 'campina_guadalete':[(0,1,[(.9,0),(.6,.35),(.5,1)]),(1,0,[(.30,0),(.2,.5),(0,.72)]),
 (1,0,[(.9,0),(.95,.6),(1,.9)]),(1,1,[(.42,0),(.2,.15),(.1,.4),(.07,.7),(0,1)]),
 (1,2,[(0,1),(1,.9)]),(2,1,[(0,.4),(.5,.45),(1,.43)]),(2,2,[(0,.45),(.4,.25),(.65,.15),(1,.1)])]}
rows=[]
for row in screen['results']:
 name=row['id']; src=row['source']; assert sha(R/src['path'])==src['sha256']
 with rasterio.open(R/src['path']) as ds: z=ds.read(1); valid=ds.read_masks(1)>0; t=ds.transform; crs=ds.crs
 assert sha(R/row['cache'])==row['cache_sha256']
 with np.load(R/row['cache']) as f: m={k:f[k] for k in f.files if k!='photo'}
 m['manual']=np.zeros(z.shape,bool)
 for r,c,x0,y0,x1,y1,reason in boxes[name]: m['manual'][r*400+int(y0*400):r*400+int(np.ceil(y1*400)),c*400+int(x0*400):c*400+int(np.ceil(x1*400))]=True
 shapes=[({'type':'LineString','coordinates':[list(t*(c*400+x*400,r*400+y*400)) for x,y in pts]},1) for r,c,pts in lines[name]]
 m['manual']|=rasterize(shapes,out_shape=z.shape,transform=t,all_touched=True,dtype='uint8').astype(bool)
 used=[]
 for collection in ('standingwater','wetland','roadlink'):
  item=next(v for v in features if v['source']==name and v['collection']==collection and 'path' in v)
  p=R/item['path']; assert sha(p)==item['sha256']; fc=read(p)
  shapes=[(transform_geom('EPSG:4326',crs,v['geometry']),1) for v in fc['features'] if v.get('geometry')]
  m[collection]=rasterize(shapes,out_shape=z.shape,transform=t,all_touched=True,dtype='uint8').astype(bool) if shapes else np.zeros(z.shape,bool)
  used.append(dict(collection=collection,path=item['path'],sha256=item['sha256'],count=item['count'],complete=item['complete']))
 m['nonpositive_or_invalid']=(z<=0)|~valid
 cuts=[('prior_anchor_50m',buffer(m['anchor'],50)),('manual_100m',buffer(m['manual'],100)),
  ('water_wetland_150m',buffer(m['standingwater']|m['wetland'],150)),('partial_roads_100m',buffer(m['roadlink'],100)),
  ('nonpositive_150m',buffer(m['nonpositive_or_invalid'],150)),('coherent_dark_75m',buffer(m['dark'],75)),
  ('fine_bright_75m',buffer(m['bright'],75)),('image_edge_100m',distance_transform_edt(np.pad(m['coverage'],1),sampling=25)[1:-1,1:-1]<=100)]
 proposed=np.ones(z.shape,bool); removed={}
 for key,cut in cuts:
  removed[key]=int((proposed&cut).sum())/1600; proposed&=~cut; m[key]=cut
 groups,n=label(proposed,np.ones((3,3),bool)); sizes=np.bincount(groups.ravel()); small=sizes<1600; small[0]=False
 m['fragments_under_1km2']=small[groups]; removed['fragments_under_1km2']=int((proposed&m['fragments_under_1km2']).sum())/1600
 proposed&=~m['fragments_under_1km2']; m['proposed_addition']=proposed
 groups,n=label(proposed,np.ones((3,3),bool)); areas=np.bincount(groups.ravel())[1:]/1600
 p=out/(name+'.npz'); np.savez_compressed(p,**m)
 gy,gx=np.gradient(z.astype(float),25); slopes=np.degrees(np.arctan(np.hypot(gx,gy)))
 rows.append(dict(id=name,source=src,cache=row['cache'],masks=str(p.relative_to(R)),masks_sha256=sha(p),transform=list(t),crs=crs.to_string(),
  proposed_addition_km2=int(proposed.sum())/1600,removed_sequential_km2=removed,components=int(n),largest_component_km2=float(areas.max()) if n else 0,
  elevation_p05_p50_p95_m=np.percentile(z[proposed],[5,50,95]).tolist() if n else [],slope_p50_p95_deg=np.percentile(slopes[proposed],[50,95]).tolist() if n else [],
  manual_boxes=boxes[name],manual_transport_lines=lines[name],features=used))
addition=sum(r['proposed_addition_km2'] for r in rows)
result=dict(status='PROPOSED_EXCLUSIONS_AWAIT_CONFIRMATION',results=rows,current_admitted_km2=7254.796875,newly_admitted_km2=0,
 proposed_addition_km2=addition,hypothetical_admitted_km2=7254.796875+addition,hypothetical_shortfall_km2=519.203125-addition,
 layouts=0,source_count_after_confirmation=8,limitations=['Dated imagery; SIOSE failed; roads partial. Minor cultivation/works remain possible.',
 'Brightness/buffers and 1 km2 fragment cut are conservative review choices, not calibrated classifiers or district-size law.',
 'Product-level ground-class LiDAR/orthometric lineage; local epoch, absolute vertical accuracy and file-level datum not independently measured.',
 'Same two examples; no new geographic count. Gross support precedes selection losses. No copying or terrain generation authorized.'])
(out/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:result[k] for k in ('proposed_addition_km2','hypothetical_shortfall_km2')}))
