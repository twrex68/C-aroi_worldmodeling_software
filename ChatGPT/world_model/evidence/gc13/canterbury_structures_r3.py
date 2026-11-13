"""Retained structural intersections for every registered candidate window.

Reuse cn13 support and cq13 frozen GNS structures. Intersections select evidence
for interpretation; neither fault proximity nor bedrock alone qualifies D02.
"""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
from collections import Counter
import numpy as np,rasterio
from rasterio.warp import transform_geom,transform_bounds
from rasterio.windows import from_bounds,Window
from affine import Affine
from scipy import ndimage
from rasterio.features import rasterize,bounds as geometry_bounds
from PIL import Image
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
sr=R/'ChatGPT/world_model/evidence/cn13/support_r1/out/REPORT.json';s=read(sr)
sp=sr.with_name('SUPPORT_MASKS.npz');assert sha(sp)==s['support_masks_sha256']
mp=R/'ChatGPT/world_model/evidence/cf13/compare_r3/out/REPORT.json';m=read(mp);t=Affine(*m['transform']);crs=m['crs']
with np.load(sp) as q:win=q['all_bedrock_candidate_window_1000m'];bed=q['all_bedrock_candidate']
assert win.sum()==110
ctxp=R/'ChatGPT/world_model/evidence/cq13/context_r1/out/REPORT.json';ctx=read(ctxp)
inputs=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in (sr,sp,mp,ctxp)]
groups={}
for kind in ('faults','folds','boundaries'):
    row=next(x for x in ctx['responses'] if x['id']==kind);p=R/row['path'];assert sha(p)==row['sha256']
    obj=read(p);assert obj['totalFeatures']==len(obj['features'])
    groups[kind]=[(f,transform_geom('EPSG:4326',crs,f['geometry'])) for f in obj['features']]
    inputs.append(dict(path=row['path'],sha256=sha(p)))
gp=R/'ChatGPT/world_model/evidence/sa13/nz_sources_r1/out/canterbury_geology_wfs.json'
assert sha(gp)=='fbf40aacb1fa6d9d64c4a8449c4db7d0adba3dc4468237916bb9486e29c23559'
groups['geology']=[(f,transform_geom('EPSG:4326',crs,f['geometry'])) for f in read(gp)['features']]
inputs.append(dict(path=gp.relative_to(R).as_posix(),sha256=sha(gp)))
labels,n=ndimage.label(bed,np.ones((3,3),bool));rows=[]
reverse=[(f,g) for f,g in groups['faults'] if any('reverse' in str(f['properties'].get(k,'')).lower() for k in ('dom_sense','sub_sense'))]
def touches(g,b,wt):
    l,bot,r,top=geometry_bounds(g)
    if r<b[0] or l>b[2] or top<b[1] or bot>b[3]:return False
    return bool(rasterize([(g,1)],out_shape=(21,21),transform=wt,all_touched=True,dtype='uint8').any())
segments=[]
for f,g in reverse:
    for line in (g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]):
        q=np.asarray(line,dtype=float)[:,:2];segments.extend(zip(q[:-1],q[1:]))
starts=np.array([v[0] for v in segments]);delta=np.array([v[1]-v[0] for v in segments]);length2=(delta*delta).sum(1)
def distance(cx,cy):
    v=np.array([cx,cy])-starts;phase=np.divide((v*delta).sum(1),length2,out=np.zeros_like(length2),where=length2>0).clip(0,1)
    return float(np.sqrt(((v-phase[:,None]*delta)**2).sum(1)).min())
for y,x in zip(*np.where(win)):
    left,top=t*(int(x)-10,int(y)-10);right,bottom=t*(int(x)+11,int(y)+11);b=[left,bottom,right,top];wt=t*Affine.translation(int(x)-10,int(y)-10);cx,cy=t*(int(x)+.5,int(y)+.5)
    hits={k:[f['id'] for f,g in v if touches(g,b,wt)] for k,v in groups.items()}
    rev=[f['id'] for f,g in reverse if touches(g,b,wt)]
    rows.append(dict(row=int(y),col=int(x),component=int(labels[y,x]),bounds=[left,bottom,right,top],centre=[cx,cy],
        intersections=hits,reverse_fault_intersections=rev,nearest_reverse_fault_m=distance(cx,cy),qualified=False))
counts=Counter(r['component'] for r in rows);crops=[]
im=R/m['image_path'];assert sha(im)==m['image_sha256'];inputs.append(dict(path=m['image_path'],sha256=sha(im)))
with rasterio.open(im) as ds:
    for comp,count in sorted(counts.items(),key=lambda v:(-v[1],v[0]))[:4]:
        rr=[v for v in rows if v['component']==comp];b=[min(v['bounds'][0] for v in rr)-1000,min(v['bounds'][1] for v in rr)-1000,max(v['bounds'][2] for v in rr)+1000,max(v['bounds'][3] for v in rr)+1000]
        # Transform the context envelope into the retained image CRS; preserve raw pixels.
        b=transform_bounds(crs,ds.crs,*b,densify_pts=21)
        w=from_bounds(*b,ds.transform).round_offsets().round_lengths().intersection(Window(0,0,ds.width,ds.height))
        rgb=ds.read([1,2,3],window=w);p=a.out/f'component_{comp}_raw.png';Image.fromarray(np.moveaxis(rgb,0,-1)).save(p)
        crops.append(dict(image_crs=ds.crs.to_string(),component=comp,windows=count,path=p.relative_to(R).as_posix(),sha256=sha(p),window=[w.col_off,w.row_off,w.width,w.height],transform=list(ds.window_transform(w))[:6],shape=list(rgb.shape),raw_pixel_sha256=hashlib.sha256(rgb.tobytes()).hexdigest()))
selected=np.zeros_like(win);any_reverse=np.zeros_like(win);any_fold=np.zeros_like(win)
for r in rows:
    y,x=r['row'],r['col'];any_reverse[y,x]=bool(r['reverse_fault_intersections']);any_fold[y,x]=bool(r['intersections']['folds']);selected[y,x]=any_reverse[y,x] or any_fold[y,x]
np.savez_compressed(a.out/'STRUCTURAL_SUPPORT.npz',registered_windows=win,reverse_crossing=any_reverse,fold_crossing=any_fold,structural_crossing=selected,qualified=np.zeros_like(win))
ids={k:{i for r in rows for i in r['intersections'][k]} for k in groups}
out=dict(status='STRUCTURAL_INTERSECTIONS_NOT_D02_CORE',inputs=inputs,shape=list(win.shape),transform=list(t)[:6],crs=crs,registered_windows=len(rows),
    component_window_counts=dict(counts),reverse_crossing_windows=int(any_reverse.sum()),fold_crossing_windows=int(any_fold.sum()),either_crossing_windows=int(selected.sum()),
    windows=rows,intersecting_features={k:[f for f,g in v if f['id'] in ids[k]] for k,v in groups.items()},raw_crops=crops,
    masks_sha256=sha(a.out/'STRUCTURAL_SUPPORT.npz'),qualified_windows=0,admitted_area_km2=0,
    limits=['Intersections use all-touched rasterization across the full 21x21-cell footprint; grid-cell contact is not a subpixel geometric or causal claim.',
            'GNS regional mapped positions have categorical accuracy, not a proven numerical error bound.',
            'Window intersection is corroborating context, not proof of ridge/valley genesis, D02-front identity, or complete catchments.',
            'Raw crops selected by counts of registered windows in unchanged candidate components; all 110 windows remain reported.'])
save(a.out/'REPORT.json',out)
print(json.dumps({k:out[k] for k in ('registered_windows','component_window_counts','reverse_crossing_windows','fold_crossing_windows','either_crossing_windows','qualified_windows')},indent=2))
