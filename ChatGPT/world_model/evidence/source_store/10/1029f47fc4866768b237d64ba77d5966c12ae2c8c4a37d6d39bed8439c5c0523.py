"""Physical width/depth review plate for the author's corrected 1.6-6 km range."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_width_revision_reader_v1 as reader
import saral_bank_preview_v2 as banks
import saral_continuous_terrain_v2 as original
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_width_revision_review_v2.json'
BG='#f8f5eb';INK='#28454a';BLUE='#2185a4';DEEP='#244d69';GRID='#d8dad1';TEAL='#b4d8db';BROWN='#b59e7c'


def font(size,bold=False):return ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if bold else 'arial.ttf'),size)


def worker(report):
    p=load_json(PROFILE)
    for q in p['inputs'].values():assert file_identity(ROOT/q['path'])['sha256']==q['sha256']
    c=load_json(ROOT/p['inputs']['candidate']['path']);v=load_json(ROOT/p['inputs']['verification']['path']);assert v['passed']
    t=reader.SaralWidthRevision(ROOT/p['inputs']['candidate']['path']);a=t.data;s=a['chainage_km']
    im=Image.new('RGB',(2800,2780),BG);d=ImageDraw.Draw(im)
    def text(x,y,value,size=27,color=INK,bold=False):d.text((x,y),value,font=font(size,bold),fill=color)
    text(65,38,'SARAL TO CARRAND | river width and depth revision',49,bold=True)
    text(65,112,'Corrected range: 1.6-6 km | Broad, shallow reaches and deeper narrows on the accepted course',29)
    for x,title,value in [(65,'NARROWEST WATER','1.6 km'),(745,'BROADEST WATER','6 km'),(1425,'BROAD MEAN DEPTH','15-20 m'),(2120,'BROAD CENTRAL DEPTH','40-50 m')]:
        text(x,192,title,23,bold=True);text(x,230,value,42,bold=True)
    text(65,315,'PROPOSED REACHES | Width changes are gradual between the labelled cores.',28,bold=True)
    with np.load(ROOT/c['basis_inputs']['context']['path'],allow_pickle=False) as f:base=f['baseline_z'];mask=f['water_feature_id'];origin=f['origin_native_yx']
    tr=t.transform;dy=t.radius*np.radians(abs(tr[5]));lat=tr[3]+tr[5]*(origin[0]+base.shape[0]/2);dx=t.radius*np.radians(tr[1])*np.cos(np.radians(lat));scale=min(1500/(base.shape[1]*dx),645/(base.shape[0]*dy));mw=round(base.shape[1]*dx*scale);mh=round(base.shape[0]*dy*scale);mx=65+(1500-mw)//2;my=380
    gy,gx=np.gradient(base.astype(float));shade=np.clip(.65-.12*gx-.15*gy,.35,.92);rgb=np.stack([211+16*shade,204+16*shade,181+20*shade],axis=-1).astype(np.uint8);rgb[np.isin(mask,[1,2,3,4,5])]=[153,200,208]
    im.paste(Image.fromarray(rgb).resize((mw,mh),Image.Resampling.BILINEAR),(mx,my))
    def mp(native):
        pts=np.asarray(native);return list(zip(mx+(pts[:,1]-origin[1])*dx*scale,my+(pts[:,0]-origin[0])*dy*scale))
    route=load_json(ROOT/c['basis_inputs']['route']['path'])
    for branch in route['features'][1:]:d.line(mp(branch['course_native_yx']),fill='#ad967e',width=2)
    ids=np.arange(len(s));left=t.native(t.offset_points(ids,a['width_km']/2)).T;right=t.native(t.offset_points(ids,-a['width_km']/2)).T
    d.polygon(mp(np.r_[left,right[::-1]]),fill=BLUE);line=mp(a['native_yx']);d.line(line,fill=BLUE,width=2)
    label_offsets={'B1':(-26,-53),'B2':(-50,-60),'B3':(-25,-58),'B4':(-20,-65),'N1':(30,46),'N2':(24,-54)}
    for r in c['broad_patches']+c['narrows']:
        x,y=line[r['sample_vertex']];ox,oy=label_offsets[r['id']];tx,ty=x+ox,y+oy
        d.line((x,y,tx,ty),fill=INK,width=2);d.ellipse((tx-25,ty-23,tx+25,ty+23),fill=BG,outline=INK,width=2);d.text((tx,ty),r['id'],font=font(23,True),fill=INK,anchor='mm')
    x,y=line[0];text(x+24,y-43,'Saral',25,bold=True);x,y=line[-1];text(x-120,y+20,'Carrand',25,bold=True)
    bx=mx+25;by=my+mh-24;bl=200*scale;d.rectangle((bx-7,by-34,bx+bl+15,by+9),fill=BG);d.line((bx,by,bx+bl,by),fill=INK,width=4);text(bx,by-31,'200 km',21)
    d.line((mx+mw-25,my+82,mx+mw-25,my+32),fill=INK,width=3);d.polygon([(mx+mw-25,my+25),(mx+mw-34,my+44),(mx+mw-16,my+44)],fill=INK);text(mx+mw-35,my+1,'N',22,bold=True);d.rectangle((mx,my,mx+mw,my+mh),outline='#8a9b92',width=2)
    text(1695,390,'CORE DISTANCES FROM SARAL',26,bold=True)
    for x,value in [(1695,'Reach / interval'),(2205,'Width'),(2390,'Mean (m)'),(2560,'Central (m)')]:text(x,443,value,23,bold=True)
    for k,r in enumerate(c['broad_patches']+c['narrows']):
        y=491+68*k;lo,hi=r['core_km'];md=r['mean_depth_min_max_m'];dep=r['central_depth_min_max_m']
        text(1695,y,f"{r['id']}  {lo}-{hi} km",25,bold=True);text(2205,y,'6 km' if r['id'][0]=='B' else '1.6 km',25);text(2390,y,f'{md[0]:.1f}-{md[1]:.1f}',24);text(2560,y,f'{dep[0]:.1f}-{dep[1]:.1f}',24)
    text(1695,927,'B: broad patches near the four plains openings.',23)
    text(1695,966,'N: deeper narrows within the steep canyon reaches.',23)
    text(65,1055,'Map: inherited surrounding terrain, accepted river course and new water ribbon with a thin visibility stroke.',24)
    text(65,1094,'The four plains-opening extents and the 135 km central steep canyon remain as approved.',25,bold=True)
    # Width profile uses equal distances and physical kilometre units.
    text(65,1165,'WIDTH ALONG THE RIVER',27,bold=True)
    x0,x1,y0,y1=155,2700,1230,1465
    def xp(km):return x0+km/s[-1]*(x1-x0)
    def yp(w):return y1-w/6.5*(y1-y0)
    for width in [0,1.6,3,4.5,6]:
        y=yp(width);d.line((x0,y,x1,y),fill=GRID,width=1);d.text((x0-15,y),f'{width:g}',font=font(22),fill=INK,anchor='rm')
    points=[(xp(ss),yp(ww)) for ss,ww in zip(s,a['width_km'])];d.polygon([(x0,y1),*points,(x1,y1)],fill=TEAL);d.line(points,fill=BLUE,width=4)
    for distance in range(0,1701,200):
        x=xp(distance);d.line((x,y1,x,y1+8),fill=INK,width=2);d.text((x,y1+14),str(distance),font=font(22),fill=INK,anchor='mt')
    text(65,1203,'km',21);text(1110,1510,'Distance downstream (km)',24)
    text(65,1570,'SUBMERGED SECTIONS | Same horizontal and vertical scales in all panels',28,bold=True)
    for k,r in enumerate(v['sections']):
        row,col=divmod(k,3);xx=65+col*915;top=1633+row*418;i=r['vertex'];ident=r['id']
        text(xx,top,f"{ident} | {r['width_km']:.1f} km wide",29,bold=True)
        text(xx,top+42,f"Mean {r['design_mean_depth_m']:.1f} m | centre {r['central_depth_m']:.1f} m",25)
        xl,xr=xx+68,xx+818;yt,yb=top+102,top+303
        def sx(v):return xl+(v+4)/8*(xr-xl)
        def sy(v):return yt+(-v)/130*(yb-yt)
        for z in [0,-50,-100]:
            y=sy(z);d.line((xl,y,xr,y),fill=GRID,width=1);d.text((xl-12,y),str(z),font=font(21),fill=INK,anchor='rm')
        for x in [-3,0,3]:
            xxp=sx(x);d.line((xxp,yt,xxp,yb),fill=GRID,width=1);d.text((xxp,yb+8),str(x),font=font(21),fill=INK,anchor='mt')
        half=r['width_km']/2;x=np.linspace(-half,half,1201);sample=t.sample_xyz(t.offset_points(np.full(len(x),i),x));dep=np.where(sample['kind']==1,sample['water_m']-sample['bed_m'],0)
        verts=[(sx(float(xx)),sy(float(-zz))) for xx,zz in zip(x,dep)]
        d.polygon([(sx(-half),sy(0)),*verts,(sx(half),sy(0))],fill='#94cbd8');d.line(verts,fill=DEEP,width=3);d.line((sx(-half),sy(0),sx(half),sy(0)),fill=BLUE,width=4)
        for side in [-1,1]:d.line((sx(side*half),sy(0),sx(side*4),sy(0)),fill=BROWN,width=4)
        d.rectangle((xl,yt,xr,yb),outline=INK,width=2)
        text(xx+210,yb+40,'Distance across river (km)',22)
        ve=((yb-yt)/130)/((xr-xl)/8000);text(xx+78,yb+73,f'Depth in m | vertical exaggeration {ve:.1f}x',21)
    text(65,2515,'Broad patches retain shallow flanks and a deeper middle; narrows are deeper but have less water cross-sectional area.',25,bold=True)
    text(65,2560,'At the same discharge, the proposed narrows would have higher mean speed. No actual speed or discharge is assigned.',25)
    text(65,2605,'Local mouth blends retain lake endpoint depths. Eleven tributary mouth ties, wider-bank joins and terrain fitting must be renewed.',24)
    text(65,2650,'The previous 8 km proposal is superseded. This plate uses 1.6-6 km throughout; final carving and hydrology are still held.',24)
    text(65,2715,'REVIEW: broad/narrow reach placement and the proposed deeper narrow sections.',28,bold=True)
    dest=report.parent/'SARAL_WIDTH_DEPTH_REVIEW_v2.png';im.save(dest)
    rec=dict(schema='saral-width-depth-review-v2',inputs=p['inputs'],plate=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),candidate_range_km=[1.6,6],numerical_checks=v['check_count'],question='Does the corrected 1.6-6 km layout work, including the four broad shallow patches and the proposed deeper narrows?',review_scope='Placement/extents of broad and narrow patches, cross-section shape and proposed narrow depths. Width limits and broad-depth ranges are already author-directed. Existing bank-character extents remain accepted.',approved=False,terrain_adopted=False,hydrology_computed=False,section_semantics='Actual candidate-reader cross-sections at saved stations. Mean labels are mathematical local means; sampled normal-crossing means are independently checked and recorded.',map_semantics='North up; physical aspect at crop midpoint; water ribbon plus a thin visibility stroke on inherited context. Not finished terrain.')
    out=report.parent/'SARAL_WIDTH_DEPTH_REVIEW_v2.json';write_new_json(out,rec);write_new_json(report,dict(passed=True,plate=rec['plate'],control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [reader,banks,original,inv]]))
