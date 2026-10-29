"""Bounded source-only adaptation of the retained postfit-preview compositor.
REUSE CHECK: postfit_preview_plates_20261028 owns this layout; plates_review_v2,
sheet_geom and dem_anchors still own tint, physical geometry and ETOPO sampling.
Scratch diagnostic only: no generated terrain and no final-height prediction.
"""
import hashlib,json,os,sys,traceback
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFont
import plates_review_v2 as R
import cearoi_s12_sheet_geom_v1 as SG
import c1_dem_anchors_v1 as DA
root=Path(__file__).resolve().parents[4]; rf=root/'v3_new_world/modeling/intermediates/rf1'
ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'; out=root/'Review/overlays and ai output/LP_R151_bed_source_20261029'
assert json.loads((ev/'bed_source_c35_readback_20261029.json').read_text())['passed']
assert not out.exists(); out.mkdir()
def failed(kind,value,tb):
    (out/'FAILURE.json').write_text(json.dumps(dict(error=''.join(traceback.format_exception(kind,value,tb))),indent=2))
sys.excepthook=failed
old=rf/'uplift_field_20261025_full_native_c34_lp/lp_uplift_field.npz'; new=rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz'
table=json.loads((new.parent/'lp_uplift_table.json').read_text()); trace=table['verified_native_import']['bed_completion']
with np.load(old) as f: starts=f['z_start']; ceilings=f['ceiling']; cls=f['source_cls']; lake=f['source_lake_id']
with np.load(new) as f: lifted=f['z_start']; limits=f['ceiling']
lab,n=nd.label(cls==5,np.ones((3,3),bool)); objects=nd.find_objects(lab); geo=SG.sheet_geom('lp',*cls.shape)
with np.load(rf/'etopo2022_windows_20260924_v1/norway_fjords.npz') as f: earth=DA.resample(f['z'].astype(float),float(np.mean(f['lat'])),2.)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21); small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18); bold=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',28)
labels=['C34 source start','C35 source start','C34 local ceiling','C35 local ceiling','ETOPO Norway context']; colors=['#646E75','#008466','#AF3942','#774BAC']; records=[]
for ident in (18,34,70):
    row=next(r for r in trace['rows'] if r['lone']==ident); sl=objects[ident-1]; pad=45
    y0,y1=max(0,sl[0].start-pad),min(cls.shape[0],sl[0].stop+pad); x0,x1=max(0,sl[1].start-pad),min(cls.shape[1],sl[1].stop+pad); ss=np.s_[y0:y1,x0:x1]
    mask=lab[ss]==ident; assert int(mask.sum())==row['footprint_cells'] and not (mask[[0,-1]].any() or mask[:,[0,-1]].any())
    dy,dx=geo.step_at((y0+y1)/2,(x0+x1)/2); lat,lon=[float(np.asarray(v).ravel()[0]) for v in geo.latlon((y0+y1)/2,(x0+x1)/2)]
    arrays=[a[ss] for a in (starts,lifted,ceilings,limits)]; ny,nx=round((y1-y0)*dy/2),round((x1-x0)*dx/2); ey,ex=np.array(earth.shape)//2
    ref=earth[ey-ny//2:ey+(ny+1)//2,ex-nx//2:ex+(nx+1)//2]; assert ref.shape==(ny,nx)
    page=Image.new('RGB',(2300,1170),'#F5F8F9'); d=ImageDraw.Draw(page); d.rectangle((0,0,2300,112),fill='#17394D')
    d.text((24,15),f'Lone {ident} — missing bed rise repaired in the source',font=bold,fill='white')
    d.text((24,62),f'LP {lat:.2f}°N {lon:.2f}°E | cell {dx:.2f} × {dy:.2f} km | north up | same tint/light',font=font,fill='white')
    sy,sx=np.array(row['source_yx'])-[y0,x0]; water=np.isin(cls[ss],(0,1,2))|(lake[ss]>0); outline=mask&~nd.binary_erosion(mask)
    for j,a in enumerate(arrays+[ref]):
        ddy,ddx=(2.,2.) if j==4 else (dy,dx); k=min(418/(a.shape[1]*ddx),430/(a.shape[0]*ddy)); zoom=(ddy*k,ddx*k)
        wet=a<=0 if j==4 else water; finite=np.where(np.isfinite(a),a,0.); q=nd.zoom(finite,zoom,order=1); wet=nd.zoom(wet.astype('uint8'),zoom,order=0).astype(bool)
        im=Image.fromarray(R.tint_shade(q,wet,1/k,1/k)); xx=24+454*j; ox=xx+(418-im.width)//2; oy=165+(430-im.height)//2
        d.text((xx,128),labels[j],font=font,fill='#183447'); page.paste(im,(ox,oy)); d.rectangle((xx,165,xx+418,595),outline='#8EA1AA',width=2)
        if j<4:
            yy,xy=np.nonzero(outline)
            for px,py in zip(ox+xy*dx*k,oy+yy*dy*k): d.point((int(px),int(py)),fill='white')
            px,py=ox+sx*dx*k,oy+sy*dy*k; d.ellipse((px-6,py-6,px+6,py+6),outline='#00E875',width=3)
        d.line((xx,620,xx+100*k,620),fill='#183447',width=4); d.text((xx,632),'100 km',font=small,fill='#183447')
    d.text((24,670),f'Green: carried source core. White: complete stamp ({mask.sum():,} cells). Core lift +{row["core_added_rise_m"]:.1f} m; same lift to start and ceiling.',font=font,fill='#183447')
    values=[a[int(sy),:].astype(float) for a in arrays]; finite=np.concatenate([v[np.isfinite(v)] for v in values]); lo,hi=float(finite.min()),float(finite.max()); bx,by,bw,bh=80,750,1630,235
    for j in range(5):
        yy=by+bh-j*bh/4; d.line((bx,yy,bx+bw,yy),fill='#D2DEE4'); d.text((8,yy-10),f'{lo+(hi-lo)*j/4:.0f}',font=small,fill='#183447')
    for v,col,label,j in zip(values,colors,labels[:4],range(4)):
        pts=[(bx+i/(len(v)-1)*bw,by+bh-(z-lo)/(hi-lo)*bh) for i,z in enumerate(v) if np.isfinite(z)]; d.line(pts,fill=col,width=3); d.text((80+j*410,712),label,font=small,fill=col)
    d.text((bx,1000),f'West–east profile through source core | 0–{(x1-x0-1)*dx:.1f} km | heights in metres',font=small,fill='#183447')
    thumb=Image.fromarray(np.where(np.isin(cls[::32,::32],(0,1,2))[...,None],np.array([194,217,232]),np.array([103,133,112])).astype('uint8')); thumb.thumbnail((245,245)); page.paste(thumb,(1980,745))
    d.rectangle((1980+x0/cls.shape[1]*thumb.width,745+y0/cls.shape[0]*thumb.height,1980+x1/cls.shape[1]*thumb.width,745+y1/cls.shape[0]*thumb.height),outline='#D52627',width=3)
    d.text((1830,1010),'LP locator | north up',font=small,fill='#183447')
    d.text((24,1050),'SOURCE PREPARATION ONLY. Ceilings are constraints, not terrain. No new erosion or final summit prediction.',font=font,fill='#A42727')
    d.text((24,1098),'Question: Are any unwanted shapes visible in the raised source before erosion?',font=bold,fill='#17394D')
    path=out/f'lone_{ident:03d}_source.png'; page.save(path)
    py,px=np.unravel_index(np.argmax(np.where(mask,arrays[1],-np.inf)),mask.shape)
    records.append(dict(lone=ident,source_yx=row['source_yx'],bbox=[y0,x0,y1,x1],subject_cells=int(mask.sum()),context_components=int(np.unique(lab[ss][lab[ss]>0]).size),source_start_max_yx=[int(py+y0),int(px+x0)],source_start_max_m=float(arrays[1][py,px]),original_core_start_m=float(arrays[1][int(sy),int(sx)]),path=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
with (out/'MANIFEST.json').open('x',encoding='utf-8') as f:
    json.dump(dict(status='SOURCE_ONLY_REVIEW',source_field=table['verified_native_import']['npz_sha256'],new_target_cells_above_3000=int(np.count_nonzero((limits>3000)&(ceilings<=3000))),terrain_generated=False,plates=records),f,indent=2);f.flush();os.fsync(f.fileno())
