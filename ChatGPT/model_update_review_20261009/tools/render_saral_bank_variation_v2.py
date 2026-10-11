"""Review varied main-river banks, with four physical plains openings."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
import saral_bank_preview_v1 as preview
import saral_continuous_terrain_v2 as prior
import inventory_carrand_v4 as inv

PROFILE=PKG/'profiles/saral_bank_variation_review_v2.json'
BG='#f8f5eb';INK='#28454a';BLUE='#257a97';GREEN='#71a47c';SHALLOW='#d4b47c';STEEP='#855c47';GRID='#d8dad1'


def font(size,bold=False):return ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if bold else 'arial.ttf'),size)


def worker(report):
    p=load_json(PROFILE)
    for row in p['inputs'].values():assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    c=load_json(ROOT/p['inputs']['candidate']['path']);v=load_json(ROOT/p['inputs']['verification']['path']);assert v['passed']
    t=preview.SaralBankPreview(ROOT/p['inputs']['candidate']['path']);a=t.banks;s=a['chainage_km']
    main=t.record;route=load_json(ROOT/main['inputs']['route']['path'])
    with np.load(ROOT/main['inputs']['context']['path'],allow_pickle=False) as f:base=f['baseline_z'];mask=f['water_feature_id'];origin=f['origin_native_yx']
    transform=t.transform;rad=t.radius;dy=rad*np.radians(abs(transform[5]));midlat=transform[3]+transform[5]*(origin[0]+base.shape[0]/2);dx=rad*np.radians(transform[1])*np.cos(np.radians(midlat))
    im=Image.new('RGB',(2800,2860),BG);d=ImageDraw.Draw(im)
    def text(x,y,value,size=28,color=INK,bold=False):d.text((x,y),value,font=font(size,bold),fill=color)
    text(65,40,'SARAL TO CARRAND | varied banks and plains openings',49,bold=True)
    text(65,111,'Four open-bank reaches | Mostly canyon | Accepted river course, width, bed and tributaries retained',28)
    for x,title,value in [(65,'MAIN RIVER','1,718 km'),(675,'TWO-SIDED CANYON','64% of route'),(1350,'FULLY OPEN BANK CORES','290 km planned'),(2150,'DISTINCT OPENINGS','4')]:
        text(x,188,title,23,bold=True);text(x,224,value,41,bold=True)
    text(65,304,'UPDATED ARRANGEMENT | Central steep two-sided canyon extended from 65 km to 135 km.',28,bold=True)
    scale=min(2330/(base.shape[1]*dx),590/(base.shape[0]*dy));mw=round(base.shape[1]*dx*scale);mh=round(base.shape[0]*dy*scale);mx=65+(2450-mw)//2;my=370+(600-mh)//2
    gy,gx=np.gradient(base.astype(float));shade=np.clip(.65-.12*gx-.15*gy,.35,.92)
    rgb=np.stack([211+16*shade,204+16*shade,181+20*shade],axis=-1).astype(np.uint8);rgb[np.isin(mask,[1,2,3,4,5])]=[153,200,208]
    im.paste(Image.fromarray(rgb).resize((mw,mh),Image.Resampling.BILINEAR),(mx,my))
    def mp(native):
        pts=np.asarray(native);return list(zip(mx+(pts[:,1]-origin[1])*dx*scale,my+(pts[:,0]-origin[0])*dy*scale))
    for f in route['features'][1:]:d.line(mp(f['course_native_yx']),fill='#af967c',width=2)
    for op in c['openings']:
        ids=np.flatnonzero((s>=op['core_km'][0])&(s<=op['core_km'][1]));sign=1 if op['side']=='left' else -1
        edge=t.native(t.offset_points(ids,sign*a['width_km'][ids]/2)).T
        outer=t.native(t.offset_points(ids,sign*(a['width_km'][ids]/2+a[op['side']+'_distance_from_shore_km'][ids,2]))).T
        d.polygon(mp(np.r_[edge,outer[::-1]]),fill=GREEN)
    for key,color in [('shallow_weight',SHALLOW),('steep_weight',STEEP)]:
        ids=np.flatnonzero(a[key]>.5)
        for group in np.split(ids,np.flatnonzero(np.diff(ids)>1)+1):
            if len(group)>1:d.line(mp(a['native_yx'][group]),fill=color,width=14)
    line=mp(a['native_yx']);d.line(line,fill=BLUE,width=4)
    for op in c['openings']:
        i=int(np.argmin(abs(s-op['centre_km'])));x,y=line[i];sign=1 if op['side']=='left' else -1
        native=t.native(t.offset_points(np.array([i]),np.array([sign*35]))).T;tx,ty=mp(native)[0]
        d.line((x,y,tx,ty),fill=INK,width=2);d.ellipse((tx-25,ty-23,tx+25,ty+23),fill=BG,outline=INK,width=2)
        d.text((tx,ty),op['id'],font=font(25,True),fill=INK,anchor='mm')
    for sec in [q for q in c['sections'] if q['id'] in ['S','D']]:
        x,y=line[sec['vertex']];d.ellipse((x-20,y-20,x+20,y+20),fill=BG,outline=INK,width=2);d.text((x,y),sec['id'],font=font(24,True),fill=INK,anchor='mm')
    x,y=line[0];text(x+30,y-90,'Saral',27,bold=True);x,y=line[-1];text(x-125,y+27,'Carrand',27,bold=True)
    bx=mx+35;by=my+mh-40;bl=200*scale;d.rectangle((bx-7,by-37,bx+bl+15,by+14),fill=BG);d.line((bx,by,bx+bl,by),fill=INK,width=4)
    for xx in [bx,bx+bl]:d.line((xx,by-6,xx,by+6),fill=INK,width=3)
    text(bx,by-33,'200 km',22)
    d.line((mx+mw-30,my+95,mx+mw-30,my+34),fill=INK,width=3);d.polygon([(mx+mw-30,my+28),(mx+mw-39,my+49),(mx+mw-21,my+49)],fill=INK);text(mx+mw-40,my+3,'N',23,bold=True)
    d.rectangle((mx,my,mx+mw,my+mh),outline='#899a92',width=2)
    # Context locator in the clear left margin of the tall main map.
    with np.load(ROOT/main['inputs']['mask']['path'],allow_pickle=False) as f:whole=f['water_feature_id']
    loc=np.empty((*whole.shape,3),np.uint8);loc[:]=[225,223,200];loc[np.isin(whole,[1,2,3,4,5])]=[141,194,204]
    lx,ly,lh=80,510,380;lat=transform[3]+transform[5]*(1120+whole.shape[0]/2);lw=round(lh*whole.shape[1]*abs(transform[1])*np.cos(np.radians(lat))/(whole.shape[0]*abs(transform[5])))
    im.paste(Image.fromarray(loc).resize((lw,lh),Image.Resampling.NEAREST),(lx,ly));text(lx,ly-44,'CONNECTED SYSTEM',22,bold=True)
    def lp(y,x):return lx+(x-2100)/whole.shape[1]*lw,ly+(y-1120)/whole.shape[0]*lh
    d.line([lp(y,x) for y,x in a['native_yx']],fill=BLUE,width=2)
    for label,y,x in [('Saral',2390,2130),('Carrand',2850,3670),('Wuran',1510,3210),('Osul',1240,3890),('Falls',1510,4490)]:xx,yy=lp(y,x);text(xx,yy,label,18,bold=True)
    text(2150,438,'BANKS OPEN INTO PLAINS',24,bold=True)
    for k,op in enumerate(c['openings']):
        text(2150,494+82*k,f"{op['id']}  {op['core_km'][0]:.0f}-{op['core_km'][1]:.0f} km",29,bold=True)
        text(2150,529+82*k,op['side'].capitalize()+' bank looking downstream',23)
    text(2150,850,'Opening ends grade over 40 km.',23)
    text(2150,902,'D: steep core 785-920 km',26,bold=True)
    text(2150,940,'30 km transitions at each end',23)
    text(65,998,'Green: low open bank   |   Ochre: shallow canyon   |   Brown: steeper canyon   |   Blue: river course',27)
    text(65,1040,'Background is inherited context. Bank bands are design controls; surrounding land is still to be fitted.',25)
    # Distance-based bank character strip keeps equal kilometres equal in width.
    x0,x1=270,2670
    def px(distance):return x0+distance/s[-1]*(x1-x0)
    for side,yy in [('left',1110),('right',1160)]:
        text(65,yy+3,side.capitalize()+' bank',25,bold=True)
        for i in range(len(s)-1):
            color='#cab495'
            if a['shallow_weight'][i]>.5:color=SHALLOW
            if a['steep_weight'][i]>.5:color=STEEP
            w=a[side+'_open_weight'][i]
            if w>0:color=GREEN if w>=1-1e-12 else '#bdd1b5'
            d.rectangle((px(s[i]),yy,px(s[i+1])+1,yy+34),fill=color)
    for distance in [0,200,400,600,800,1000,1200,1400,1600]:
        x=px(distance);d.line((x,1200,x,1208),fill=INK,width=2);d.text((x,1215),str(distance),font=font(22),fill=INK,anchor='mt')
    text(1080,1255,'Distance downstream from Saral (km)',25)
    text(65,1322,'BANK CHARACTER | Cross-sections look downstream. Left bank is left in each section; height is relative to local water.',27,bold=True)
    sections=c['sections']
    for k,sec in enumerate(sections):
        row,col=divmod(k,3);xx=65+col*910;top=1390+row*570;i=sec['vertex'];ident=sec['id']
        op=next((q for q in c['openings'] if q['id']==ident),None)
        title=(op['side'].capitalize()+' bank opens to plains') if op else ('Shallow canyon' if ident=='S' else 'Longer steep canyon')
        text(xx,top,ident+' | '+title,28,bold=True)
        text(xx,top+42,f"{sec['chainage_km']:.0f} km from Saral | water width {sec['water_width_km']:.1f} km",24)
        ext=18 if op else 5;xlo,xhi=xx+74,xx+818;ylo,yhi=top+110,top+398
        zlo,zhi=-150,300
        def sx(x):return xlo+(x+ext)/(2*ext)*(xhi-xlo)
        def sy(z):return yhi-(z-zlo)/(zhi-zlo)*(yhi-ylo)
        for z in [-100,0,100,200,300]:
            yy=sy(z);d.line((xlo,yy,xhi,yy),fill=GRID,width=1);d.text((xlo-12,yy),str(z),font=font(21),fill=INK,anchor='rm')
        for x in np.linspace(-ext,ext,5):
            xp=sx(x);d.line((xp,ylo,xp,yhi),fill=GRID,width=1);d.text((xp,yhi+10),f'{x:g}',font=font(21),fill=INK,anchor='mt')
        half=a['width_km'][i]/2;dep=a['depth_m'][i]
        cross=np.linspace(-ext,ext,1001);r=np.maximum(abs(cross)-half,0);height=np.zeros(len(cross));valid=np.ones(len(cross),bool)
        for side,sel in [('left',cross<0),('right',cross>=0)]:
            ds=a[side+'_distance_from_shore_km'][i];zs=a[side+'_height_above_water_m'][i];q=np.clip((r-ds[2])/(ds[3]-ds[2]),0,1)
            h=np.interp(r,ds[:3],zs[:3]);h=np.where(r>ds[2],zs[2]+(zs[3]-zs[2])*q*q*(3-2*q),h);height[sel]=h[sel];valid[sel]&=r[sel]<=ds[3]
        wet=abs(cross)<half;height[wet]=-dep*np.clip((half-abs(cross[wet]))/(.62*half),0,1)
        verts=[(sx(x),sy(z)) for x,z in zip(cross[valid],height[valid])]
        d.polygon([(verts[0][0],yhi),*verts,(verts[-1][0],yhi)],fill='#c9b394');d.line(verts,fill='#806044',width=3)
        wetverts=[(sx(-half),sy(0)),(sx(-.38*half),sy(-dep)),(sx(.38*half),sy(-dep)),(sx(half),sy(0))]
        d.polygon(wetverts,fill='#9dcfdc');d.line((sx(-half),sy(0),sx(half),sy(0)),fill=BLUE,width=3)
        d.rectangle((xlo,ylo,xhi,yhi),outline=INK,width=2);text(xx+205,yhi+47,'Distance across river and banks (km)',22)
        ve=((yhi-ylo)/(zhi-zlo))/((xhi-xlo)/(2*ext*1000));text(xx+118,yhi+82,f'Height in m | vertical exaggeration {ve:.1f}x',22)
    text(65,2530,'OPEN BANKS: roughly +3 m near the water, then +24-32 m over 12-16 km; no enclosing wall on that side.',26,bold=True)
    text(65,2578,'Beyond these section crops, outer joins continue for 15-46 km, at designed grades no steeper than 8 m/km (0.8%).',25)
    text(65,2620,'The opposite walls remain. Two shallow-canyon reaches and two steeper reaches add variation between the openings.',25)
    text(65,2680,'River levels, beds, widths and tributary profiles stay fixed. Protected-land joins, full terrain fitting and hydrology remain pending.',24)
    text(65,2760,'REQUESTED CHANGE APPLIED: central steep core +70 km; four plains openings and all other reach layouts retained.',28,bold=True)
    path=report.parent/'SARAL_BANK_VARIATION_REVIEW_v2.png';im.save(path)
    rec=dict(schema='saral-bank-variation-review-v2',inputs=p['inputs'],plate=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path)),review_role='Confirmation of author-requested amendment; original arrangement accepted with this extension',amendment=dict(previous_core_km=[785,850],new_core_km=[785,920],length_added_km=70),scope=c['scope'],numerical_checks=v['check_count'],approved=False,terrain_adopted=False,map_semantics='North up, physical aspect at crop midpoint; design bank bands and exaggerated course strokes on inherited context; not finished terrain.',section_semantics='Exact proposed controls at six saved stations; inner +/-18 km at openings and +/-5 km at other examples. Stated vertical exaggeration. Long outer joins extend beyond section crops.')
    control=report.parent/'SARAL_BANK_VARIATION_REVIEW_v2.json';write_new_json(control,rec);write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),**file_identity(control)),plate=rec['plate']))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [preview,prior,inv]]))
