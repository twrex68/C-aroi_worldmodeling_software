"""R151 scratch plates for two complete lones; read-only terrain.
REUSE CHECK: plates_review_v2 supplies tint/physical light; the R150 compositor
supplies F80/ETOPO comparison but its fixed ten-plate output cannot be rerun.
This under-100-line scratch layout only marks saved core/crest locations.
"""
from pathlib import Path
import hashlib, json
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
import plates_review_v2 as R
import c1_dem_anchors_v1 as DA
import cearoi_s12_sheet_geom_v1 as SG

root=Path(__file__).resolve().parents[4]
rf=root/'v3_new_world/modeling/intermediates/rf1'
out=root/'Review/overlays and ai output/LP_R151_summit_reading_20261028'
assert not out.exists(); out.mkdir(parents=True)
src=rf/'mountain_lem_20261027_candidatefirst_full_v61_lp'
rows={x['lone']:x for x in json.loads((root/'ChatGPT/world_model/evidence/LP_R04_20261025/lone_fit_saved_audit_20261028_v5.json').read_text(encoding='utf-8-sig'))['failing_rows']}
z=np.load(src/'lp_lem.npy',mmap_mode='r'); raw=np.load(src/'lp_lem_raw.npy',mmap_mode='r')
f80=np.load(rf/'drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy',mmap_mode='r')
with np.load(rf/'partition_20260924_v17d_lp/lp_partition.npz') as p: cls=p['cls']; lake=p['lake_id']
lab,n=nd.label(cls==5,np.ones((3,3),bool)); objects=nd.find_objects(lab)
geo=SG.sheet_geom('lp',*z.shape); font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19); bold=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',27)
def write(d,xy,s,b=False,color='#183447'): d.text(xy,s,font=bold if b else font,fill=color)
def render(a,box,dy,dx):
    y0,x0,y1,x1=box; q=np.asarray(a[y0:y1,x0:x1],np.float64)
    water=np.isin(cls[y0:y1,x0:x1],(0,1,2)) | (lake[y0:y1,x0:x1]>0)
    k=min(1.0,570/max(q.shape[1],q.shape[0]*dy/dx)); zoom=(dy/dx*k,k)
    q=nd.zoom(q,zoom,order=1); water=nd.zoom(water.astype('uint8'),zoom,order=0).astype(bool)
    return Image.fromarray(R.tint_shade(q,water,dx/k,dx/k)),k
manifest=[]
for lone in (18,34):
    row=rows[lone]; sl=objects[lone-1]; pad=45
    y0=max(0,sl[0].start-pad); x0=max(0,sl[1].start-pad)
    y1=min(z.shape[0],sl[0].stop+pad); x1=min(z.shape[1],sl[1].stop+pad); box=(y0,x0,y1,x1)
    cy,cx=(y0+y1)/2,(x0+x1)/2; dy,dx=geo.step_at(cy,cx)
    lat,lon=(float(np.asarray(v).ravel()[0]) for v in geo.latlon(cy,cx))
    pics=[]; labels=['v61 Stage D fitted','v61 Stage D raw','F80 complete-chain comparison']
    for a in (z,raw,f80): pics.append(render(a,box,dy,dx)[0])
    with np.load(rf/'etopo2022_windows_20260924_v1/norway_fjords.npz') as e:
        earth=DA.resample(e['z'].astype(np.float64),float(np.mean(e['lat'])),dx)
    h=min(earth.shape); yc=(earth.shape[0]-h)//2; xc=(earth.shape[1]-h)//2
    pics.append(Image.fromarray(R.tint_shade(np.maximum(earth[yc:yc+h,xc:xc+h],0),earth[yc:yc+h,xc:xc+h]<=0,dx,dx)))
    labels.append('ETOPO Norway; same light/tint')
    page=Image.new('RGB',(2020,1000),'#F5F8F9'); d=ImageDraw.Draw(page)
    d.rectangle((0,0,2020,110),fill='#12364E'); write(d,(28,14),f'Lone {lone}: core, final crest and highest ceiling',True,'white')
    write(d,(28,65),f'LP {lat:.2f}°N {lon:.2f}°E | native bbox {box} | cell {dx:.2f} × {dy:.2f} km',color='#DCE9F0')
    for j,(pic,label) in enumerate(zip(pics,labels)):
        xx=20+500*j; write(d,(xx,130),label)
        panel=R.fit(pic,460); page.paste(panel,(xx,170)); d.rectangle((xx,170,xx+460,630),outline='#718A9A',width=2)
        if j<3:
            scale=460/max(pic.size); dw,dh=int(pic.width*scale),int(pic.height*scale)
            ox,oy=(460-dw)//2,(460-dh)//2
            for name,key,color in [('core','raw_crest_yx','#00CF5C'),('crest','final_crest_yx','#D62828'),('ceiling','target_crest_yx','#F3C542')]:
                yy,xy=row[key]; px=xx+ox+int(dw*(xy-x0)/(x1-x0)); py=170+oy+int(dh*(yy-y0)/(y1-y0))
                d.ellipse((px-7,py-7,px+7,py+7),outline=color,width=4)
                if j==0: write(d,(px+7,py-13),name,color=color)
    write(d,(25,660),f'Green source/raw core: target {row["raw_crest_local_target"]:.0f} m, fitted {row["raw_crest_final_height"]:.0f} m')
    write(d,(25,690),f'Red final high point: {row["final_max"]:.0f} m, local ceiling {row["local_target"]:.0f} m')
    write(d,(25,720),f'Yellow highest-ceiling point: ceiling {row["component_target"]:.0f} m; raw {row["target_crest_raw_height"]:.0f} m')
    span=(x1-x0)*dx; write(d,(25,750),f'Scale: 100 km ≈ {100/span*dw:.0f} panel px | north up, east right | green=core, red=final crest, yellow=highest ceiling')
    d.line((25,790,25+int(100/span*dw),790),fill='#183447',width=4)
    write(d,(25,830),'Review candidate; not accepted geography, hydrology or GIS.',True,'#9B1B1B')
    write(d,(25,875),'Question: Is the displaced high shoulder a separate intended massif, or should the original core remain dominant?')
    path=out/f'lone_{lone:03d}_core_vs_shoulder.png'; page.save(path)
    manifest.append(dict(lone=lone,box=box,component_px=row['px'],markers=3,path=str(path.relative_to(root)),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
with (out/'MANIFEST.json').open('w',encoding='utf-8',newline='\n') as f:
    json.dump(dict(schema='r151-summit-reading-v1',status='REVIEW_ONLY',plates=manifest,terrain_accepted=False),f,indent=2); f.write('\n')
