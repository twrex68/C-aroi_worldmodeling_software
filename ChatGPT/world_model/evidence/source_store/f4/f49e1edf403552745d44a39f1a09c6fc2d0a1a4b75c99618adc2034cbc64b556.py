"""Measured review plate of the held Saral side-canyon section proposal."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
import inventory_carrand_v4 as inv

PROFILE=PKG/'profiles/saral_tributaries_review_v3.json'
BG='#f8f5eb';INK='#28454a';WATER='#247996';LAND='#c7ae8d';GRID='#d8dad1'
COLORS={0:WATER,1:'#567961',2:'#b37b3b',3:'#80687c'}


def font(size,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if bold else 'arial.ttf'),size)


def worker(report):
    p=load_json(PROFILE)
    for row in p['inputs'].values():assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    c=load_json(ROOT/p['inputs']['candidate']['path']);v=load_json(ROOT/p['inputs']['verification']['path'])
    assert v['passed']
    route=load_json(ROOT/c['inputs']['route']['path']);main=load_json(ROOT/c['inputs']['main_sections']['path'])
    with np.load(ROOT/main['inputs']['context']['path'],allow_pickle=False) as a:base=a['baseline_z'];mask=a['water_feature_id'];origin=a['origin_native_yx']
    with np.load(ROOT/c['payload']['path'],allow_pickle=False) as a:data={k:a[k] for k in a.files}
    world,frame=inv.geometry(load_json(ROOT/c['inputs']['geometry']['path']));t=frame.transform
    dy=world.planet.radius_m/1000*np.radians(abs(t[5]))
    im=Image.new('RGB',(2800,2660),BG);d=ImageDraw.Draw(im)
    def text(x,y,s,size=28,fill=INK,bold=False):d.text((x,y),s,font=font(size,bold),fill=fill)
    text(65,38,'SARAL SIDE CANYONS | tributary section proposal',51,bold=True)
    text(65,111,'All approved courses retained | North up | Widths, depths and canyon character for review',29)
    for x,title,value in [(65,'LARGER TRIBUTARIES','11'),(650,'SMALLER BRANCHES','22'),(1240,'HEADWATER GULLIES','44'),(1880,'COMBINED SIDE COURSES','3,425 km')]:
        text(x,190,title,24,bold=True);text(x,225,value,47,bold=True)
    text(65,313,'WHOLE SARAL COURSE',30,bold=True)
    text(1570,313,'CENTRAL FAMILY | sections A-C',30,bold=True)
    gy,gx=np.gradient(base.astype(float));shade=np.clip(.65-.12*gx-.15*gy,.35,.92)
    rgb=np.stack([211+16*shade,204+16*shade,181+20*shade],axis=-1).astype(np.uint8)
    rgb[np.isin(mask,[1,2,3,4,5])]=[153,200,208]
    lookup={f['id']:f for f in route['features']}
    family=[f for f in route['features'] if f['id']=='saral.6' or f['id'].startswith('saral.6.')]
    pts=np.concatenate([np.asarray(f['course_native_yx']) for f in family]);lo=pts.min(axis=0)-9;hi=pts.max(axis=0)+9
    def map_panel(box,bounds,features,bar_km,zoom=False):
        x0,y0,x1,y1=box;lo,hi=bounds
        lat=t[3]+t[5]*(lo[0]+hi[0])/2;dx=world.planet.radius_m/1000*np.radians(t[1])*np.cos(np.radians(lat))
        scale=min((x1-x0)/((hi[1]-lo[1])*dx),(y1-y0)/((hi[0]-lo[0])*dy))
        w=int((hi[1]-lo[1])*dx*scale);h=int((hi[0]-lo[0])*dy*scale);mx=x0+(x1-x0-w)//2;my=y0+(y1-y0-h)//2
        crop=Image.fromarray(rgb).crop((lo[1]-origin[1],lo[0]-origin[0],hi[1]-origin[1],hi[0]-origin[0])).resize((w,h),Image.Resampling.BILINEAR)
        im.paste(crop,(mx,my));d.rectangle((mx,my,mx+w,my+h),outline='#8a9993',width=2)
        def mp(points):
            a=np.asarray(points);return list(zip(mx+(a[:,1]-lo[1])*dx*scale,my+(a[:,0]-lo[0])*dy*scale))
        # Clip drawing to its own panel; the zoom cannot spill into labels.
        overlay=Image.new('RGBA',(w,h));od=ImageDraw.Draw(overlay)
        for f in features:
            line=[(x-mx,y-my) for x,y in mp(f['course_native_yx'])]
            width=({0:6,1:5,2:4,3:3} if zoom else {0:5,1:3,2:2,3:2})[f['depth']]
            od.line(line,fill=COLORS[f['depth']],width=width)
        im.paste(overlay,(mx,my),overlay)
        bx=mx+28;by=my+h-35;bl=bar_km*scale
        d.rectangle((bx-8,by-38,bx+bl+22,by+14),fill=BG)
        d.line((bx,by,bx+bl,by),fill=INK,width=4)
        for xx in [bx,bx+bl]:d.line((xx,by-7,xx,by+7),fill=INK,width=3)
        text(bx,by-34,str(bar_km)+' km',23)
        d.line((mx+w-30,my+85,mx+w-30,my+32),fill=INK,width=3)
        d.polygon([(mx+w-30,my+27),(mx+w-38,my+45),(mx+w-22,my+45)],fill=INK);text(mx+w-39,my+3,'N',23,bold=True)
        return mp,(mx,my,w,h)
    mp,rect=map_panel((65,370,1460,900),(origin,origin+np.array(base.shape)),route['features'],200)
    boxpoints=mp([lo,hi]);d.rectangle((*boxpoints[0],*boxpoints[1]),outline='#c86541',width=3)
    mainpoints=mp(route['features'][0]['course_native_yx']);x,y=mainpoints[0];text(x+32,y-100,'Saral',26,bold=True)
    x,y=mainpoints[-1];text(x-100,y+18,'Carrand',26,bold=True)
    text(65,925,'Orange box locates the enlarged family. Background: inherited land context.',25)
    zmp,zrect=map_panel((1570,370,2735,960),(lo,hi),[route['features'][0],*family],25,True)
    # Whole connected-system locator occupies the clear space beside the zoom.
    with np.load(ROOT/main['inputs']['mask']['path'],allow_pickle=False) as a:whole=a['water_feature_id']
    loc=np.empty((*whole.shape,3),np.uint8);loc[:]=[225,223,200];loc[np.isin(whole,[1,2,3,4,5])]=[141,194,204]
    lx,ly,lh=1580,525,390
    midlat=t[3]+t[5]*(1120+whole.shape[0]/2)
    lw=round(lh*whole.shape[1]*abs(t[1])*np.cos(np.radians(midlat))/(whole.shape[0]*abs(t[5])))
    im.paste(Image.fromarray(loc).resize((lw,lh),Image.Resampling.NEAREST),(lx,ly))
    text(lx,ly-45,'CONNECTED SYSTEM',23,bold=True)
    def lp(y,x):return lx+(x-2100)/whole.shape[1]*lw,ly+(y-1120)/whole.shape[0]*lh
    for label,yy,xx in [('Saral',2390,2130),('Carrand',2850,3670),('Wuran',1510,3210),('Osul',1240,3890),('Falls',1510,4490)]:
        xx,yy=lp(yy,xx);text(xx,yy,label,19,bold=True)
    d.line([lp(y,x) for y,x in route['features'][0]['course_native_yx']],fill=WATER,width=2)
    for sec in c['sections']:
        x,y=zmp([sec['native_yx']])[0];ox,oy={'A':(65,30),'B':(75,-10),'C':(-65,-48)}[sec['id']]
        d.line((x,y,x+ox,y+oy),fill=INK,width=2);d.ellipse((x-5,y-5,x+5,y+5),fill=INK)
        d.ellipse((x+ox-20,y+oy-20,x+ox+20,y+oy+20),fill=BG,outline=INK,width=2)
        d.text((x+ox,y+oy),sec['id'],font=font(26,True),fill=INK,anchor='mm')
    for x,label,rank in [(65,'Accepted main river',0),(660,'Larger tributaries',1),(1280,'Smaller branches',2),(1920,'Headwater gullies',3)]:
        d.line((x,1010,x+48,1010),fill=COLORS[rank],width=5);text(x+63,990,label,26)
    text(65,1041,'Map lines are exaggerated for visibility. They show courses, not computed currents or completed canyon banks.',26)
    text(65,1110,'THREE RELATED SECTIONS | Each panel has its own marked scale; water is the local height datum.',29,bold=True)
    for k,sec in enumerate(c['sections']):
        xx=65+k*910;top=1170;rank=sec['rank'];names={1:'Larger tributary',2:'Smaller branch',3:'Headwater gully'}
        text(xx,top,sec['id']+' | '+names[rank],31,bold=True)
        text(xx,top+46,f"Channel {sec['width_m']:.0f} m wide / {sec['depth_m']:.1f} m deep",27)
        text(xx,top+84,f"Canyon spans {sec['rim_span_km']:.2f} km between rims",25)
        x0,x1=xx+78,xx+823;y0,y1=top+140,top+490
        ext={1:1.,2:.4,3:.18}[rank];zlo,zhi={1:(-30,170),2:(-15,110),3:(-8,65)}[rank]
        def sx(v):return x0+(v+ext)/(2*ext)*(x1-x0)
        def sy(v):return y1-(v-zlo)/(zhi-zlo)*(y1-y0)
        ticks={1:[-20,0,50,100,150],2:[0,25,50,75,100],3:[0,20,40,60]}[rank]
        for z in ticks:
            yy=sy(z);d.line((x0,yy,x1,yy),fill=GRID,width=1);d.text((x0-12,yy),str(z),font=font(22),fill=INK,anchor='rm')
        for x in np.linspace(-ext,ext,5):
            xp=sx(x);d.line((xp,y0,xp,y1),fill=GRID,width=1);d.text((xp,y1+10),str(round(x*1000)),font=font(22),fill=INK,anchor='mt')
        line=list(zip([sx(x) for x in sec['offset_km']],[sy(z) for z in sec['height_above_water_m']]))
        d.polygon([(line[0][0],y1),*line,(line[-1][0],y1)],fill=LAND)
        half=sec['width_m']/2000;dep=sec['depth_m']
        wet=[(sx(-half),sy(0)),(sx(-half*.38),sy(-dep)),(sx(half*.38),sy(-dep)),(sx(half),sy(0))]
        d.polygon(wet,fill='#9cd0dc');d.line(line,fill='#7e6045',width=4);d.line((sx(-half),sy(0),sx(half),sy(0)),fill=WATER,width=4)
        d.rectangle((x0,y0,x1,y1),outline=INK,width=2)
        text(xx+240,y1+45,'distance across canyon (m)',23)
        ve=((y1-y0)/(zhi-zlo))/((x1-x0)/(2*ext*1000));text(xx+105,y1+82,f'Height: metres | vertical exaggeration {ve:.1f}x',23)
    text(65,1796,'RANGES ACROSS ALL 77 COURSES',28,bold=True)
    text(65,1840,'Larger: channels 158-1,355 m wide; 6-22 m deep away from joins. Smaller: 35-282 m / 2-8 m. Headwaters: 8-88 m / 1-4 m.',26)
    text(65,1881,'At main-river junctions, the larger tributaries deepen to the receiving bed: 24-100 m. Their mapped courses stay fixed.',26)
    text(65,1945,'LARGER TRIBUTARY A | head to main river',28,bold=True)
    b=next(b for b in c['branches'] if b['id']=='saral.6');prefix=b['payload_prefix']+'_'
    s=data[prefix+'chainage_km'];water=data[prefix+'water_m'];bed=data[prefix+'bed_m']
    x0,x1=150,2670;y0,y1=2010,2320;zlo=np.floor(bed.min()/25)*25;zhi=np.ceil(water.max()/25)*25
    def px(v):return x0+v/s[-1]*(x1-x0)
    def py(v):return y1-(v-zlo)/(zhi-zlo)*(y1-y0)
    d.rectangle((px(.86*s[-1]),y0,x1,y1),fill='#e8dfca')
    for z in np.arange(zlo,zhi+1,25):
        yy=py(z);d.line((x0,yy,x1,yy),fill=GRID,width=1);d.text((x0-12,yy),str(round(z)),font=font(22),fill=INK,anchor='rm')
    for distance in [0,40,80,120,float(s[-1])]:
        x=px(distance);d.line((x,y0,x,y1),fill=GRID,width=1);d.text((x,y1+12),str(round(distance)),font=font(22),fill=INK,anchor='mt')
    for values,col in [(water,WATER),(bed,'#826043')]:d.line([(px(a),py(b)) for a,b in zip(s,values)],fill=col,width=5)
    d.rectangle((x0,y0,x1,y1),outline=INK,width=2)
    text(95,1976,'m MSL',22);text(270,2380,'Distance from tributary head (km)',24)
    text(1150,2380,'Blue: reference water   Brown: bed',24)
    text(2070,2380,'Shaded: junction deepening',23)
    text(65,2460,'Reference water defines channel geometry; flow permanence and discharge remain unset. Regional land fitting is still required.',25)
    text(65,2500,'Some reference water is up to 51 m above coarse land support. This is recorded for source fitting; final terrain is not claimed.',25)
    text(65,2570,'REVIEW: accept this tributary hierarchy and canyon character, or adjust their sizes or depth.',30,bold=True)
    dest=report.parent/'SARAL_TRIBUTARY_SECTIONS_REVIEW_v3.png';im.save(dest)
    control=report.parent/'SARAL_TRIBUTARY_SECTIONS_REVIEW_v3.json'
    rec=dict(schema='saral-tributary-review-v3',inputs=p['inputs'],plate=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),question=c['question'],options=['Accept tributary canyon concept','Adjust tributary sizes or depths'],scope=c['scope'],numerical_checks=v['check_count'],map='North up; local spherical metric aspect; exaggerated course lines; inherited shading only.',approved=False,render_visually_checked=False)
    write_new_json(control,rec);write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),**file_identity(control)),plate=rec['plate']))


if __name__=='__main__':
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(inv.__file__)]))
