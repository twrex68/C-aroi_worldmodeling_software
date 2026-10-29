"""Bounded R151 comparison plates from the retained in-memory fit trace.
REUSE CHECK: plates_review_v2 supplies scientific tint/light; sheet_geom supplies
physical cells; dem_anchors supplies ETOPO resampling. No terrain generation.
"""
import base64, hashlib, io, json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
import plates_review_v2 as R
import c1_dem_anchors_v1 as DA
import cearoi_s12_sheet_geom_v1 as SG
root=Path(__file__).resolve().parents[4]; rf=root/'v3_new_world/modeling/intermediates/rf1'
log=root/'ChatGPT/world_model/evidence/LP_R04_20261025/postfit_trace_20261028_r5.log'
trace=json.loads(log.read_text(encoding='utf-8-sig')); assert trace['baseline_bit_exact']
packed=base64.b64decode(trace['preview_npz_base64']); data=np.load(io.BytesIO(packed))
core_trial='--source-core-trial' in sys.argv
if core_trial:
    packed=(root/'ChatGPT/world_model/evidence/LP_R04_20261025/source_core_preview_20261028.npz').read_bytes(); data=np.load(io.BytesIO(packed))
    data={k:data[k] for k in data.files}; changed=data['l70_before']!=data['l70_after']; assert not changed[:60].any() and not changed[-60:].any()
    for k in ('l70_before','l70_after','l70_source'): data[k]=data[k][60:-60]
    data['l70_box'][0]+=60; data['l70_box'][2]-=60
    next(r for r in trace['rows'] if r['lone']==70)['fit_target']=2925.279052734375
out=root/'Review/overlays and ai output'/('LP_R151_source_core_20261028_r2' if core_trial else 'LP_R151_postfit_previews_20261028'); assert not out.exists(); out.mkdir()
(out/'bounded_previews.npz').write_bytes(packed)
old=rf/'mountain_lem_20261027_candidatefirst_full_v61_lp'; f80=np.load(rf/'drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy',mmap_mode='r')
routes=json.loads((old/'pass_routes_v19.json').read_text(encoding='utf-8')); route=next(r for r in routes if r['id']==16)
with np.load(rf/'partition_20260924_v17d_lp/lp_partition.npz') as a: cls=a['cls']; lake=a['lake_id']
lab,n=nd.label(cls==5,np.ones((3,3),bool)); geo=SG.sheet_geom('lp',*cls.shape)
with np.load(rf/'etopo2022_windows_20260924_v1/norway_fjords.npz') as a: earth=DA.resample(a['z'].astype(float),float(np.mean(a['lat'])),2.0)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21); bold=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',28)
small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18); manifest=[]
colors=['#626D73','#BC2F36','#008466','#734EA6']
for key in (('l70',) if core_trial else ('l18','l70','p16')):
    y0,x0,y1,x1=map(int,data[key+'_box']); ss=(slice(y0,y1),slice(x0,x1)); dy,dx=geo.step_at((y0+y1)/2,(x0+x1)/2)
    lat,lon=[float(np.asarray(v).ravel()[0]) for v in geo.latlon((y0+y1)/2,(x0+x1)/2)]
    arrays=[data[key+'_source'],data[key+'_before'],data[key+'_after'],np.asarray(f80[ss])]
    ny,nx=max(1,round((y1-y0)*dy/2)),max(1,round((x1-x0)*dx/2)); ey,ex=earth.shape[0]//2,earth.shape[1]//2
    ref=earth[max(0,ey-ny//2):min(earth.shape[0],ey+(ny+1)//2),max(0,ex-nx//2):min(earth.shape[1],ex+(nx+1)//2)]
    assert ref.shape==(ny,nx), 'Reference window does not cover the physical extent'
    page=Image.new('RGB',(2300,1170),'#F5F8F9'); d=ImageDraw.Draw(page)
    title='Pass 16' if key=='p16' else 'Lone '+key[1:]
    d.rectangle((0,0,2300,112),fill='#17394D'); d.text((24,16),title+' — bounded post-fit proposal',font=bold,fill='white')
    d.text((24,63),f'LP {lat:.2f}°N {lon:.2f}°E | cell {dx:.2f} × {dy:.2f} km | full bbox {(y0,x0,y1,x1)} | same tint and light',font=font,fill='white')
    labels=['Source reference','v61 fitted','Proposed fit','F80 complete-chain baseline','ETOPO Norway reference']
    water=np.isin(cls[ss],(0,1,2)) | (lake[ss]>0)
    panels=[]
    for j,a in enumerate(arrays+[ref]):
        ddy,ddx=(2.,2.) if j==4 else (dy,dx); kk=min(418/(a.shape[1]*ddx),430/(a.shape[0]*ddy))
        zoom=(ddy*kk,ddx*kk); q=nd.zoom(a.astype(float),zoom,order=1); w=nd.zoom((a<=0 if j==4 else water).astype('uint8'),zoom,order=0).astype(bool)
        im=Image.fromarray(R.tint_shade(q,w,1/kk,1/kk)); xx=24+454*j; ox=xx+(418-im.width)//2; oy=165+(430-im.height)//2
        d.text((xx,128),labels[j],font=font,fill='#183447'); page.paste(im,(ox,oy)); d.rectangle((xx,165,xx+418,595),outline='#8EA1AA',width=2)
        panels.append((ox,oy,kk)); bar=100*kk; d.line((xx,620,xx+bar,620),fill='#183447',width=4); d.text((xx,630),'100 km',font=small,fill='#183447')
    if key!='p16':
        row=next(r for r in trace['rows'] if r['lone']==int(key[1:])); sy,sx=np.array(row['source_yx'])-[y0,x0]; cy,cx=np.array(row['model_core_yx'])-[y0,x0]
        vy,vx=float(cy-sy),float(cx-sx)
        if abs(vy)+abs(vx)<1: vy,vx=0.,1.
        bounds=[sorted(((-sy/vy,(y1-y0-1-sy)/vy))) if vy else [-np.inf,np.inf],sorted(((-sx/vx,(x1-x0-1-sx)/vx))) if vx else [-np.inf,np.inf]]
        tt=np.linspace(max(b[0] for b in bounds),min(b[1] for b in bounds),220); py=sy+tt*vy; px=sx+tt*vx
        for j,(ox,oy,kk) in enumerate(panels[:4]):
            for yy,xx,col in ((sy,sx,'#26DB70'),(cy,cx,'#FFD94A')):
                xp,yp=ox+xx*dx*kk,oy+yy*dy*kk; d.ellipse((xp-6,yp-6,xp+6,yp+6),outline=col,width=3)
        note=f'Green: source maximum. Yellow: model summit before the final fit. Proposed summit target {row["fit_target"]:.1f} m.'
        if core_trial: note='Source-apex alternative: summit restored at green marker (2925.3 m); 4075 cells changed, including 1725 outside the footprint; no held cells changed.'
        question='Question: Keep this core placement and terrain shape for the LP refit?'
    else:
        py=np.array(route['y'])-y0; px=np.array(route['x'])-x0
        note='38 cells raised; counter-climb 383.7 → 0.0 m; route, usable crest and shape checks pass; crest and endpoint heights retained.'
        question='Question: Does this graded pass repair retain the broad saddle you want?'
    dist=np.r_[0,np.cumsum(np.hypot(np.diff(py)*dy,np.diff(px)*dx))]; values=[nd.map_coordinates(a.astype(float),[py,px],order=1) for a in arrays]
    lo=min(v.min() for v in values); hi=max(v.max() for v in values); hi=max(hi,lo+1); bx,by,bw,bh=80,740,1630,245
    for j in range(5):
        yy=by+bh-j*bh/4; d.line((bx,yy,bx+bw,yy),fill='#D2DEE4'); d.text((8,yy-10),f'{lo+(hi-lo)*j/4:.0f}',font=small,fill='#183447')
    for v,col in zip(values,colors): d.line(list(zip(bx+dist/max(dist[-1],1)*bw,by+bh-(v-lo)/(hi-lo)*bh)),fill=col,width=3)
    d.text((bx,1000),f'Profile distance 0–{dist[-1]:.1f} km | height metres | '+('same saved crossing route' if key=='p16' else 'transect through both marked positions'),font=small,fill='#183447')
    for j,label in enumerate(labels[:4]): d.text((80+j*410,701),label,font=small,fill=colors[j])
    thumb=Image.fromarray(np.where(np.isin(cls[::32,::32],(0,1,2))[...,None],np.array([194,217,232]),np.array([103,133,112])).astype('uint8')); thumb.thumbnail((245,245))
    page.paste(thumb,(1980,745)); d.rectangle((1980+x0/cls.shape[1]*thumb.width,745+y0/cls.shape[0]*thumb.height,1980+x1/cls.shape[1]*thumb.width,745+y1/cls.shape[0]*thumb.height),outline='#D52627',width=3)
    d.text((1830,1010),'Locator: LP | north up',font=small,fill='#183447'); d.text((24,665),note,font=font,fill='#183447')
    d.text((24,1050),'Numerical preview only. Not a completed v62 generation or accepted geography, hydrology or GIS.',font=font,fill='#A42727')
    d.text((24,1098),question,font=bold,fill='#17394D'); path=out/(key+'_proposal.png'); page.save(path)
    manifest.append(dict(feature=key,box=[y0,x0,y1,x1],subject_pixels=int((lab[ss]==int(key[1:])).sum()) if key!='p16' else 722,context_lone_components=int(np.unique(lab[ss][lab[ss]>0]).size),changed_cells=int(np.count_nonzero(arrays[2]!=arrays[1])),path=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
(out/'MANIFEST.json').write_text(json.dumps(dict(status='BOUNDED_POSTFIT_PREVIEW',trace_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),preview_npz_sha256=hashlib.sha256(packed).hexdigest(),plates=manifest),indent=2),encoding='utf-8')
print(json.dumps(manifest))
