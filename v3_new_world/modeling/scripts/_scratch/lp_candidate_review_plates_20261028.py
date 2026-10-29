"""R150 review-only plate compositor; no terrain write.
REUSE CHECK: plates_review_v2 supplies fixed tint/light, physical scaling and
ETOPO resampling; its three-panel output cannot show Stage D beside F80 plus
locator, status, red findings and one question. This scratch layout adds those.
"""
from pathlib import Path
import hashlib, json, math
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont
import plates_review_v2 as R
import c1_dem_anchors_v1 as DA
import cearoi_s12_sheet_geom_v1 as SG
root=Path(__file__).resolve().parents[4]; rf=root/'v3_new_world/modeling/intermediates/rf1'
out=root/'Review/overlays and ai output/LP_candidatefirst_review_20261028_r4'
assert not out.exists(); out.mkdir(parents=True)
candidate=rf/'mountain_lem_20261027_candidatefirst_full_v61_lp/lp_lem.npy'
baseline=rf/'drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy'
z=np.load(candidate,mmap_mode='r'); old=np.load(baseline,mmap_mode='r')
p=np.load(rf/'partition_20260924_v17d_lp/lp_partition.npz',allow_pickle=False)
cls=p['cls']; lid=p['lake_id']; H,W=z.shape; assert old.shape==(H,W)==cls.shape==lid.shape==(7572,8192)
geo=SG.sheet_geom('lp',H,W); report=json.loads((candidate.parent/'report.json').read_text(encoding='utf-8'))
summits=sorted(report['lone_summit_list'],key=lambda r:(r['y'],r['x'])); assert len(summits)==46
F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18); B=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',23)
specs=[('01','Whole LP review surface',(0,0,H,W),'none','Which regions need closer visual review?'),
 ('02','P5 / R04 mountain front',(3030,4090,3650,4780),'himalaya_front','Does the west front read as a natural range?'),
 ('03','Carrand shores and four lakes',(1060,2060,3490,4870),'us_poster','Do the four approved lake footprints sit naturally in surrounding terrain?'),
 ('04','North fjord upland',(450,3270,1350,4300),'norway_fjords','Does the upland have the intended fjord character?'),
 ('05','Riftlands',(2670,4880,3330,5580),'ethiopian_rift','Does the Riftlands relief read as a coherent rift system?'),
 ('06','Isolated plain',(3130,5100,3780,5770),'kansas_poster','Does this plain keep enough subdued relief?'),
 ('07','Lone cluster 18',(310,4310,780,4790),'norway_fjords','Is lone 18 visibly one mountain despite its red gate?'),
 ('08','Pass complex 16',(2290,1810,2780,2330),'alps','Is there a plausible traversable route through pass 16?')]
for oy,ox,hh,ww in ((2021,3226,1329,1564),(1372,3337,475,696),(1192,3714,421,551),(2281,2180,285,356)):
    y0,x0,y1,x1=specs[2][2]; assert y0<=oy and x0<=ox and oy+hh<=y1 and ox+ww<=x1
def render(a,box,dy,dx):
    y0,x0,y1,x1=box; q=np.asarray(a[y0:y1,x0:x1],np.float64)
    water=np.isin(cls[y0:y1,x0:x1],(0,1,2)) | (lid[y0:y1,x0:x1]>0)
    k=min(1.0,700/max(q.shape[1],q.shape[0]*dy/dx)); zoom=(dy/dx*k,k)
    q=ndimage.zoom(q,zoom,order=1); water=ndimage.zoom(water.astype('uint8'),zoom,order=0).astype(bool)
    return Image.fromarray(R.tint_shade(q,water,dx/k,dx/k)),k
def earth(ref,span,km):
    if ref=='none': return None,'F80 comparison only'
    if ref.endswith('_poster'):
        name=('united-states-of-america-detailed-3d-rendering-of-a-shaded-relief-map-with-rivers-and-lakes-colored-by-elevation-created-with-satellite-data-2PMPNYK-4090093884.jpg' if ref=='us_poster' else 'kansas-topographic-map-476027560.jpg')
        return Image.open('\\\\?\\'+str(R.REFDIR/name)).convert('RGB'),'Earth reference poster (own scale)'
    with np.load(rf/'etopo2022_windows_20260924_v1'/f'{ref}.npz',allow_pickle=False) as e:
        a=DA.resample(e['z'].astype(np.float64),float(np.mean(e['lat'])),km)
    n=max(2,min(a.shape[0],a.shape[1],int(max(span)/km))); y=(a.shape[0]-n)//2; x=(a.shape[1]-n)//2
    a=a[y:y+n,x:x+n]; return Image.fromarray(R.tint_shade(np.maximum(a,0),a<=0,km,km)),f'ETOPO 2022 {ref}; same light/tint'
def font(draw,xy,s,bold=False,fill='#193447'):
    draw.text(xy,s,font=B if bold else F,fill=fill)
def make(code,title,box,ref,question,group=None):
    y0,x0,y1,x1=box; cy,cx=(y0+y1)/2,(x0+x1)/2; dy,dx=geo.step_at(cy,cx)
    lat,lon=(float(np.asarray(v).ravel()[0]) for v in geo.latlon(cy,cx))
    im,k=render(z,box,dy,dx); prior,_=render(old,box,dy,dx)
    span=((x1-x0)*dx,(y1-y0)*dy); er,elab=earth(ref,span,dx/k)
    page=Image.new('RGB',(1480,1110 if group else 870),'#F4F7F8'); d=ImageDraw.Draw(page)
    d.rectangle((0,0,1480,118),fill='#12364E'); font(d,(28,18),f'{code}  {title}',True,'white')
    font(d,(28,60),f'LP {lat:.2f}°N, {lon:.2f}°E  |  native y{int(cy)} x{int(cx)}  |  span {span[0]:.0f} × {span[1]:.0f} km  |  cell {dx:.2f} × {dy:.2f} km','', '#DCE9F0')
    for j,(pic,label) in enumerate(((im,'Stage D v61 review candidate'),(prior,'F80 LP comparison'),(er,elab))):
        xx=25+j*485; font(d,(xx,130),label); panel=R.fit(pic if pic else Image.new('RGB',(460,460),'#E6EDF0'))
        page.paste(panel,(xx,160)); d.rectangle((xx,160,xx+460,620),outline='#718A9A',width=2)
    sc=460/max(im.size); dw,dh=int(im.width*sc),int(im.height*sc); ox,oy=(460-dw)//2,(460-dh)//2
    if code=='01': font(d,(1010,210),'Readback: 153 / 153 tiles',True); font(d,(1010,255),'45 height-only summit findings'); font(d,(1010,300),'RED: lone 18 and pass 16')
    marks=group if group is not None else (summits if code=='01' else [r for r in summits if y0<=r['y']<y1 and x0<=r['x']<x1])
    for r in marks:
        yy,xx=r['y'],r['x']; px=25+ox+int(dw*(xx-x0)/(x1-x0)); py=160+oy+int(dh*(yy-y0)/(y1-y0))
        if 25<=px<485 and 160<=py<620:
            color='#D62828' if r['reason_v43']!='height_off_local_target_v56' else '#F3C542'
            d.ellipse((px-5,py-5,px+5,py+5),outline=color,width=3)
            if code in ('07','09','10'): font(d,(px+6,py-10),str(r['lone']),fill=color)
    if code in ('01','08'):
        py=160+oy+int(dh*(2537-y0)/(y1-y0)); px=25+ox+int(dw*(2068-x0)/(x1-x0))
        if 25<=px<485 and 160<=py<620: d.rectangle((px-9,py-9,px+9,py+9),outline='#D62828',width=3); font(d,(px+10,py-12),'P16',fill='#D62828')
    loc=Image.new('RGB',(170,150),'#E8EFF2'); ld=ImageDraw.Draw(loc); sample=np.isin(cls[::64,::64],(0,1,2))
    loc.paste(Image.fromarray(np.where(sample,100,190).astype('uint8')).convert('RGB').resize((170,150)),(0,0))
    ld.rectangle((int(x0/W*170),int(y0/H*150),int(x1/W*170),int(y1/H*150)),outline='#D62828',width=3)
    page.paste(loc,(25,640)); font(d,(213,646),'Locator: LP sheet; red box = crop')
    font(d,(213,676),f'Scale: 100 km ≈ {100/span[0]*dw:.0f} panel px  |  fixed 315°/45° light')
    d.line((213,742,213+int(100/span[0]*dw),742),fill='#193447',width=4)
    font(d,(213,706),'Legend: blue water; green–brown relief; yellow = R148 summit; red = R150 gate')
    if code=='07': font(d,(213,764),'L18: target 5,054 m; realized 2,970 m; cluster-tie gate RED',fill='#9B1B1B')
    if code=='08': font(d,(213,764),'P16: route unproven; 383.7 m counter-climb; 12/13 passes proven',fill='#9B1B1B')
    font(d,(25,804 if not group else 1044),'Review candidate; not accepted geography, hydrology or GIS.',True,'#9B1B1B')
    font(d,(25,835 if not group else 1073),'Question: '+question,fill='#193447')
    if group:
        for i,r in enumerate(group):
            col=i//12; row=i%12; xx=25+col*715; yy=812+row*19
            font(d,(xx,yy),f"L{r['lone']:03d}  y{r['y']} x{r['x']}  target {r['target_used_m']:.0f} m  realized {r['top']:.0f} m",fill='#9B1B1B' if r['lone']==18 else '#193447')
    path=out/f'{code}_{title.lower().replace(" ","_").replace("/","_")}.png'; page.save(path)
    return dict(code=code,path=str(path.relative_to(root)),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),box=list(box),reference=ref,question=question,marked_lones=[r['lone'] for r in marks])
rows=[make(*s) for s in specs]
for code,group in (('09',summits[:23]),('10',summits[23:])):
    ys=[r['y'] for r in group]; xs=[r['x'] for r in group]
    box=(max(0,min(ys)-160),max(0,min(xs)-160),min(H,max(ys)+161),min(W,max(xs)+161))
    rows.append(make(code,'Summit findings '+('A' if code=='09' else 'B'),box,'norway_fjords' if code=='09' else 'alps','Which summit discrepancies should guide later repair?',group))
assert len(rows)==10 and sorted(rows[8]['marked_lones']+rows[9]['marked_lones'])==sorted(r['lone'] for r in summits)
with (out/'MANIFEST.json').open('w',encoding='utf-8',newline='\n') as manifest_file:
    manifest_file.write(json.dumps(dict(schema='lp-candidate-review-plates-v1',status='REVIEW_PENDING',coverage=dict(plates=10,lones=46,approved_lakes=4,pass16=True),plates=rows,terrain_accepted=False,gis_ready=False),indent=2)+'\n')
print(json.dumps(dict(plates=len(rows),lones=46,files=[r['path'] for r in rows])))
