"""Measured Saral section review plate from the explicit proposal arrays."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import inventory_carrand_v4 as inv

PROFILE=PKG/'profiles/saral_sections_review_v2.json'
BG='#f8f5eb';INK='#28454a';BLUE='#257a97';LAND='#c9b394';GRID='#d8dad1'

def font(size,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if bold else 'arial.ttf'),size)

def worker(report):
    p=load_json(PROFILE)
    for row in p['inputs'].values():assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    c=load_json(ROOT/p['inputs']['candidate']['path']);route=load_json(ROOT/c['inputs']['route']['path'])
    ver=load_json(ROOT/p['inputs']['verification']['path'])
    with np.load(ROOT/c['payload']['path'],allow_pickle=False) as a:data={k:a[k] for k in a.files}
    with np.load(ROOT/c['inputs']['context']['path'],allow_pickle=False) as a:base=a['baseline_z'];mask=a['water_feature_id'];origin=a['origin_native_yx']
    with np.load(ROOT/ver['regional_context']['path'],allow_pickle=False) as a:regional=a['regional_support_m']
    world,frame=inv.geometry(load_json(ROOT/c['inputs']['geometry']['path']));t=frame.transform
    im=Image.new('RGB',(2800,2440),BG);d=ImageDraw.Draw(im)
    def text(x,y,s,size=29,fill=INK,bold=False):d.text((x,y),s,font=font(size,bold),fill=fill)
    text(65,40,'SARAL TO CARRAND | canyon section proposal',52,bold=True)
    text(65,112,'Approved irregular course retained | North up | New widths, beds and bank character for review',30)
    text(65,183,'MAIN COURSE',25,bold=True);text(65,219,'1,718 km',43,bold=True)
    text(405,183,'WATER WIDTH',25,bold=True);text(405,219,'1.6-3.3 km',43,bold=True)
    text(850,183,'THALWEG DEPTH',25,bold=True);text(850,219,'10-109 m',43,bold=True)
    text(1320,183,'RIMS ABOVE WATER',25,bold=True);text(1320,219,'66-228 m',43,bold=True)
    text(1880,183,'TOTAL WATER DESCENT',25,bold=True);text(1880,219,'400 m',43,bold=True)
    text(65,296,'COURSE CONTEXT | A-C locate the sections below. The blue line locates the river; line width is exaggerated.',29,bold=True)
    # Physical aspect at the crop centre; no invented current paths or shaded new terrain.
    midy=origin[0]+base.shape[0]/2;lat=t[3]+t[5]*midy
    dy=world.planet.radius_m/1000*np.radians(abs(t[5]));dx=world.planet.radius_m/1000*np.radians(t[1])*np.cos(np.radians(lat))
    scale=min(2420/(base.shape[1]*dx),480/(base.shape[0]*dy))
    mw,mh=round(base.shape[1]*dx*scale),round(base.shape[0]*dy*scale);mx=65+(2420-mw)//2;my=353+(480-mh)//2
    # Relative inherited shading only; not a new elevation surface.
    gy,gx=np.gradient(base.astype(float));shade=np.clip(.65-.12*gx-.15*gy,.35,.92)
    land=np.stack([211+16*shade,204+16*shade,181+20*shade],axis=-1).astype(np.uint8)
    land[np.isin(mask,[1,2,3,4,5])]=[153,200,208]
    bg=Image.fromarray(land).resize((mw,mh),Image.Resampling.LANCZOS);im.paste(bg,(mx,my));d.rectangle((mx,my,mx+mw,my+mh),outline='#8a9993',width=2)
    def mp(points):
        a=np.asarray(points);return list(zip(mx+(a[:,1]-origin[1])*dx*scale,my+(a[:,0]-origin[0])*dy*scale))
    for f in route['features'][1:]:d.line(mp(f['course_native_yx']),fill='#9b7556',width=2)
    points=mp(data['native_yx']);d.line(points,fill=BLUE,width=5)
    for sec in c['sections']:
        x,y=points[sec['vertex']];d.ellipse((x-22,y-22,x+22,y+22),fill=BG,outline=INK,width=3);d.text((x,y),sec['id'],font=font(29,True),fill=INK,anchor='mm')
    x,y=points[0];text(max(mx+8,x-125),min(my+mh-38,y+18),'Saral mouth',26,bold=True)
    x,y=points[-1];d.line((x,y,x+30,y-35),fill=INK,width=2);text(x+34,y-57,'Carrand mouth',26,bold=True)
    barx=mx+35;bary=my+mh-42;barlen=200*scale
    d.line((barx,bary,barx+barlen,bary),fill=INK,width=4)
    for xx in [barx,barx+barlen]:d.line((xx,bary-7,xx,bary+7),fill=INK,width=3)
    text(barx,bary-38,'200 km',24)
    d.line((mx+mw-35,my+100,mx+mw-35,my+35),fill=INK,width=4);d.polygon([(mx+mw-35,my+27),(mx+mw-45,my+48),(mx+mw-25,my+48)],fill=INK);text(mx+mw-46,my+2,'N',24,bold=True)
    text(65,852,'Brown lines: approved tributary canyon courses; their physical beds and flow status remain to be fitted.',27)
    text(65,891,'Background shading is inherited land context. This map does not depict completed raised land or exact new banks.',27)
    # Whole-system locator in the unused left margin; retired code 6 omitted.
    with np.load(ROOT/c['inputs']['mask']['path'],allow_pickle=False) as a:whole=a['water_feature_id']
    loc=np.empty((*whole.shape,3),np.uint8);loc[:]=[225,223,200];loc[np.isin(whole,[1,2,3,4,5])]=[141,194,204]
    midlat=t[3]+t[5]*(1120+whole.shape[0]/2)
    lxkm=world.planet.radius_m/1000*np.radians(t[1])*np.cos(np.radians(midlat));lykm=dy
    lscale=min(600/(whole.shape[1]*lxkm),385/(whole.shape[0]*lykm))
    lw,lh=round(whole.shape[1]*lxkm*lscale),round(whole.shape[0]*lykm*lscale);lx=95;ly=430
    im.paste(Image.fromarray(loc).resize((lw,lh),Image.Resampling.NEAREST),(lx,ly))
    def lp(a):
        a=np.asarray(a);return list(zip(lx+(a[:,1]-2100)/whole.shape[1]*lw,ly+(a[:,0]-1120)/whole.shape[0]*lh))
    d.line(lp(data['native_yx']),fill=BLUE,width=3)
    text(lx,ly-52,'CONNECTED SYSTEM',25,bold=True)
    for label,yy,xx in [('Saral',2390,2130),('Carrand',2850,3670),('Wuran',1510,3210),('Osul',1240,3890),('Falls',1510,4590)]:
        x,y=lp([[yy,xx]])[0];text(x,y,label,21,bold=True)
    text(2030,390,'LAKE JOINS',26,bold=True)
    text(2030,440,'Saral: water 1,044 m / bed 1,034 m',25)
    text(2030,480,'Carrand: water 645 m / bed 536 m',25)
    text(2030,537,'Accepted lake cells remain unchanged.',24)
    text(2030,607,'MEAN WATER GRADE',26,bold=True)
    text(2030,653,'0.23 m per km toward Carrand',25)
    text(2030,708,'Water widths exclude dry terraces.',24)
    text(2030,747,'Canyon widths run from rim to rim.',24)
    # Three actual transverse sections at identical horizontal/vertical axes.
    text(65,961,'CROSS-SECTIONS | Heights relative to local water; distances across the canyon. Vertical scale exaggerated.',30,bold=True)
    for j,row in enumerate(c['sections']):
        xx=65+j*900;top=1027;text(xx,top,row['id']+' | '+str(round(row['chainage_km']))+' km from Saral',31,bold=True)
        text(xx,top+45,f"Water {row['water_width_km']:.1f} km | depth {row['thalweg_depth_m']:.0f} m | canyon {row['rim_to_rim_width_km']:.1f} km",26)
        x0,x1=xx+65,xx+820;y0,y1=top+110,top+427
        def sx(x):return x0+(x+4)/8*(x1-x0)
        def sy(z):return y1-(z+150)/450*(y1-y0)
        for z in [-100,0,100,200,300]:
            yy=sy(z);d.line((x0,yy,x1,yy),fill=GRID,width=1);d.text((x0-12,yy),str(z),font=font(22),fill=INK,anchor='rm')
        for x in [-4,-2,0,2,4]:
            xp=sx(x);d.line((xp,y0,xp,y1),fill=GRID,width=1);d.text((xp,y1+12),str(x),font=font(22),fill=INK,anchor='mt')
        line=list(zip([sx(x) for x in row['offset_km']],[sy(z) for z in row['height_above_water_m']]))
        d.polygon([(line[0][0],y1),*line,(line[-1][0],y1)],fill=LAND)
        half=row['water_width_km']/2;dep=row['thalweg_depth_m']
        wet=[(sx(-half),sy(0)),(sx(-half*.38),sy(-dep)),(sx(half*.38),sy(-dep)),(sx(half),sy(0))]
        d.polygon(wet,fill='#a2d3de');d.line(line,fill='#806044',width=4);d.line((sx(-half),sy(0),sx(half),sy(0)),fill=BLUE,width=4)
        d.rectangle((x0,y0,x1,y1),outline=INK,width=2);text(xx+330,y1+47,'distance (km)',23)
        ve=((y1-y0)/450)/((x1-x0)/8000);text(xx+80,y1+84,f'Vertical exaggeration {ve:.1f}x',23)
    text(65,1609,'LONG PROFILE | Separate water and bed; exact joins to the accepted lake levels and bed cells.',30,bold=True)
    x0,x1=150,2670;y0,y1=1686,2080
    def px(s):return x0+s/data['chainage_km'][-1]*(x1-x0)
    def py(z):return y1-(z-450)/800*(y1-y0)
    for h in [500,650,800,950,1100,1250]:
        yy=py(h);d.line((x0,yy,x1,yy),fill=GRID,width=1);d.text((x0-15,yy),str(h),font=font(23),fill=INK,anchor='rm')
    for s in [0,400,800,1200,1600]:
        xx=px(s);d.line((xx,y0,xx,y1),fill=GRID,width=1);d.text((xx,y1+12),str(s),font=font(23),fill=INK,anchor='mt')
    s=data['chainage_km'];profiles=[(regional,'#979846',3),(data['bed_m'],'#87613e',4),(data['water_m'],BLUE,5)]
    for vals,col,width in profiles:d.line(list(zip([px(v) for v in s],[py(v) for v in vals])),fill=col,width=width)
    d.rectangle((x0,y0,x1,y1),outline=INK,width=2);text(80,1652,'m MSL',23);text(1200,2120,'distance from Saral (km)',25)
    for xx,label,col in [(370,'Water',BLUE),(620,'Bed','#87613e'),(870,'Coarse regional support (not finished land)','#979846')]:
        d.line((xx,2180,xx+52,2180),fill=col,width=5);text(xx+70,2163,label,26)
    text(65,2222,'Land fitting remains: water is up to 32 m above coarse support locally; rims also need relief and regional blending.',27)
    text(65,2265,'Proposed dimensions and bank character only. Tributary sections, protected-land joins, full bank topology and hydraulics remain pending.',25)
    text(65,2320,'REVIEW: accept this Saral canyon concept, or adjust its width, depth or character.',32,bold=True)
    dest=report.parent/'SARAL_CANYON_SECTIONS_REVIEW_v2.png';im.save(dest)
    control=report.parent/'SARAL_CANYON_SECTIONS_REVIEW_v2.json'
    rec=dict(schema='saral-sections-review-v2',inputs=p['inputs'],plate={'path':dest.relative_to(ROOT).as_posix(),**file_identity(dest)},
        question='Accept this Saral main-canyon concept: 1.6-3.3 km water width, 10-109 m depth, varied terraces and 66-228 m rims above water, or adjust its width, depth or character?',
        options=['Accept canyon concept','Adjust canyon dimensions or character'],scope=c['scope'],
        map_context='Inherited shading; metric aspect at crop midpoint. Main line width exaggerated. Tributaries show approved course only.',
        cross_section_axes={'horizontal_km':[-4,4],'vertical_m_relative_water':[-150,300]},
        long_profile_axes={'distance_km':[0,float(s[-1])],'height_m_MSL':[450,1250]},
        numerical_verification_checks=ver['check_count'],approved=False,hydraulics_computed=False,terrain_adopted=False)
    write_new_json(control,rec);write_new_json(report,dict(passed=True,control={'path':control.relative_to(ROOT).as_posix(),**file_identity(control)},plate=rec['plate']))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(inv.__file__)]))
