"""Fourth and final bounded-cycle plate: saved lone-70 and pass-16 comparisons.
REUSE CHECK: postfit_preview_plates_20261028 supplies the five-panel/profile
layout; existing tint, geometry and ETOPO resampling remain the renderers.
Scratch only. One PNG and one manifest, never a plate per audit row.
"""
import hashlib,json,os,sys,traceback
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFont
import plates_review_v2 as R
import cearoi_s12_sheet_geom_v1 as SG
import c1_dem_anchors_v1 as DA
root=Path(__file__).resolve().parents[4]; rf=root/'v3_new_world/modeling/intermediates/rf1'; ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=root/'Review/overlays and ai output/LP_R151_bed_prefix_20261029'; assert not out.exists(); out.mkdir()
def failed(kind,value,tb):
    (out/'FAILURE.json').write_text(json.dumps(dict(error=''.join(traceback.format_exception(kind,value,tb))),indent=2))
sys.excepthook=failed
assert json.loads((ev/'bed_prefix5_readback_20261029.json').read_text())['passed']
audit=json.loads((ev/'bed_prefix_core_audit_20261029.json').read_text()); row=next(r for r in audit['rows'] if r['lone']==70)
paths=[rf/'mountain_lem_20261027_lp_candidatefirst_prefix5_v61/lp_lem.npy',rf/'mountain_lem_20261029_lp_bed_prefix5_v62/lp_lem.npy',rf/'mountain_lem_20261027_candidatefirst_full_v61_lp/lp_lem.npy',rf/'drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy']
heights=[np.load(p,mmap_mode='r') for p in paths]
with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f: cls=f['source_cls']; lake=f['source_lake_id']
lab,n=nd.label(cls==5,np.ones((3,3),bool)); geo=SG.sheet_geom('lp',*cls.shape)
with np.load(rf/'etopo2022_windows_20260924_v1/norway_fjords.npz') as f: earth=DA.resample(f['z'].astype(float),float(np.mean(f['lat'])),2.)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21); small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18); bold=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',27)
page=Image.new('RGB',(2300,2180),'#F5F8F9'); d=ImageDraw.Draw(page); d.rectangle((0,0,2300,110),fill='#17394D')
d.text((24,14),'Raised-bed diagnostic — original core and broad pass',font=bold,fill='white')
d.text((24,62),'Equal-duration comparison in panels 1–2. Full v61 and F80 are separate historical context.',font=font,fill='white')
labels=['v61 / C34 — five steps','v62 / C35 — five steps','v61 — full Stage D','F80 — complete chain','ETOPO Norway context']; colors=['#646E75','#008466','#AF3942','#774BAC']; records=[]
for case,ident in enumerate((70,16)):
    top=125+case*970
    if case==0:
        y0,x0,y1,x1=row['bbox']; y0-=45;x0-=45;y1+=45;x1+=45; title='Lone 70'; sy,sx=row['source_yx']
    else:
        route=audit['pass16_routes'][1]; ry=np.array(route['y']);rx=np.array(route['x']); y0,y1=int(ry.min())-35,int(ry.max())+36;x0,x1=int(rx.min())-35,int(rx.max())+36;title='Pass 16'
    assert 0<=y0<y1<=cls.shape[0] and 0<=x0<x1<=cls.shape[1]; ss=np.s_[y0:y1,x0:x1]; dy,dx=geo.step_at((y0+y1)/2,(x0+x1)/2)
    lat,lon=[float(np.asarray(v).ravel()[0]) for v in geo.latlon((y0+y1)/2,(x0+x1)/2)]; d.text((24,top),f'{title} | {lat:.2f}°N {lon:.2f}°E | cell {dx:.2f} × {dy:.2f} km | north up',font=bold,fill='#183447')
    arrays=[np.asarray(a[ss]) for a in heights]; water=np.isin(cls[ss],(0,1,2))|(lake[ss]>0); ny,nx=round((y1-y0)*dy/2),round((x1-x0)*dx/2); ey,ex=np.array(earth.shape)//2
    ref=earth[ey-ny//2:ey+(ny+1)//2,ex-nx//2:ex+(nx+1)//2]; assert ref.shape==(ny,nx)
    if case==0:
        py=np.full(x1-x0,sy-y0,dtype=float); px=np.arange(x1-x0,dtype=float); mask=lab[ss]==70; assert int(mask.sum())==row['full_footprint_cells']
        note=f'Green: original core. Yellow: each terrain maximum. Core deficit: {row["stages"][0]["core_deficit_m"]:.1f} → {row["stages"][1]["core_deficit_m"]:.1f} m (five steps).'
    else:
        py=ry-y0;px=rx-x0; note='Yellow: the complete saved crossing route from this diagnostic; all profiles sample these same coordinates.'
    for j,a in enumerate(arrays+[ref]):
        ddy,ddx=(2.,2.) if j==4 else (dy,dx); k=min(418/(a.shape[1]*ddx),430/(a.shape[0]*ddy)); zoom=(ddy*k,ddx*k)
        q=nd.zoom(a.astype(float),zoom,order=1); wet=nd.zoom((a<=0 if j==4 else water).astype('uint8'),zoom,order=0).astype(bool)
        im=Image.fromarray(R.tint_shade(q,wet,1/k,1/k)); xx=24+454*j; ox=xx+(418-im.width)//2; oy=top+80+(430-im.height)//2
        d.text((xx,top+44),labels[j],font=font,fill='#183447');page.paste(im,(ox,oy));d.rectangle((xx,top+80,xx+418,top+510),outline='#8EA1AA',width=2)
        if j<4:
            if case==0:
                yy,xy=np.unravel_index(np.argmax(np.where(mask,a,-np.inf)),mask.shape)
                for cy,cx,col in ((sy-y0,sx-x0,'#00E875'),(yy,xy,'#FFD94A')):
                    xp,yp=ox+cx*dx*k,oy+cy*dy*k;d.ellipse((xp-6,yp-6,xp+6,yp+6),outline=col,width=3)
            else:d.line(list(zip(ox+px*dx*k,oy+py*dy*k)),fill='#FFD94A',width=2)
        d.line((xx,top+535,xx+100*k,top+535),fill='#183447',width=4);d.text((xx,top+546),'100 km',font=small,fill='#183447')
    d.text((24,top+581),note,font=font,fill='#183447'); dist=np.r_[0,np.cumsum(np.hypot(np.diff(py)*dy,np.diff(px)*dx))]
    vals=[nd.map_coordinates(a.astype(float),[py,px],order=1) for a in arrays];lo=min(v.min() for v in vals);hi=max(v.max() for v in vals); bx,by,bw,bh=80,top+660,1630,190
    for j in range(5):
        yy=by+bh-j*bh/4;d.line((bx,yy,bx+bw,yy),fill='#D2DEE4');d.text((8,yy-10),f'{lo+(hi-lo)*j/4:.0f}',font=small,fill='#183447')
    for v,col,label,j in zip(vals,colors,labels[:4],range(4)):
        d.line(list(zip(bx+dist/max(dist[-1],1)*bw,by+bh-(v-lo)/max(hi-lo,1)*bh)),fill=col,width=3);d.text((80+j*410,top+623),label,font=small,fill=col)
    d.text((80,top+863),f'Profile 0–{dist[-1]:.1f} km | height metres | '+('west–east through original core' if case==0 else 'same saved route'),font=small,fill='#183447')
    thumb=Image.fromarray(np.where(np.isin(cls[::32,::32],(0,1,2))[...,None],np.array([194,217,232]),np.array([103,133,112])).astype('uint8'));thumb.thumbnail((245,220));page.paste(thumb,(1980,top+640))
    d.rectangle((1980+x0/cls.shape[1]*thumb.width,top+640+y0/cls.shape[0]*thumb.height,1980+x1/cls.shape[1]*thumb.width,top+640+y1/cls.shape[0]*thumb.height),outline='#D52627',width=3)
    records.append(dict(subject=title,bbox=[y0,x0,y1,x1],context_lones=int(np.unique(lab[ss][lab[ss]>0]).size),subject_cells=int(mask.sum()) if case==0 else None,route_points=len(py) if case else None))
d.text((24,2070),'Five-step diagnostic only: full-duration core dominance, detail and landform acceptance remain unproven.',font=font,fill='#A42727')
d.text((24,2115),'Question: Does this diagnostic reveal an unwanted landform?',font=bold,fill='#17394D');path=out/'bed_prefix_comparison.png';page.save(path)
with (out/'MANIFEST.json').open('x',encoding='utf-8') as f:
    json.dump(dict(status='FIVE_STEP_DIAGNOSTIC_ONLY',plate_count=1,cycle_plate_count=4,terrain_accepted=False,subjects=records,path=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest()),f,indent=2);f.flush();os.fsync(f.fileno())
