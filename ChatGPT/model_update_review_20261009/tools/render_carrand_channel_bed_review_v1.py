"""Native-bank basin extent and three-family bed-depth decision plate."""
from pathlib import Path
import math
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw,ImageFont
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
import inventory_carrand_v4 as inv
import build_carrand_families_v1 as families
PROFILE=PKG/'profiles/carrand_channel_bed_review_v1.json'
def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    beds=load_json(paths['beds']);depth=families.payload(beds);part=load_json(paths['partition']);features=families.payload(part)['feature_code'];domain=features>0
    levels=load_json(paths['levels']);surface=families.payload(levels)['water_surface_m'];design=load_json(paths['design']);origin=depth['native_origin_yx'];oy,ox=origin
    with np.load(paths['source_view'],allow_pickle=False) as a:water=a['water_feature_id'];terrain=a['baseline_z']
    with np.load(paths['patch'],allow_pickle=False) as a:wet=a['wet_after']
    with np.load(paths['whole_mask'],allow_pickle=False) as a:whole=a['water_feature_id']
    saral=load_json(paths['saral']);falls=load_json(paths['falls']);world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform
    font=lambda n:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n)
    bold=lambda n:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
    im=Image.new('RGB',(2190,1890),'#f7f5ef');d=ImageDraw.Draw(im);ink='#183642';muted='#566a70';blue='#256ca0';shallow='#bc8755';deep='#757596'
    d.text((35,25),'CARRAND | northern basin extents and bed depth',font=bold(36),fill=ink)
    d.text((35,80),'REVIEW CANDIDATE   Accepted water levels and shorelines; proposed basin limits and three illustrative bed families.',font=font(25),fill=muted)
    # Main view uses a local distance aspect; the overview is a labelled locator.
    y0,y1,x0,x1=1460,2140,3800,4660;latitude=math.radians(t[3]+t[4]*(x0+x1)/2+t[5]*(y0+y1)/2)
    dy=world.planet.radius_m*abs(math.radians(t[5]))/1000;dx=world.planet.radius_m*abs(math.radians(t[1]))*math.cos(latitude)/1000
    mh=1100;mw=round((x1-x0)*dx/((y1-y0)*dy)*mh);mx,my=290,155
    rgb=np.full((*water.shape,3),(226,221,204),np.uint8);rgb[wet]=(174,208,216)
    for code,col in {1:(112,177,197),2:(120,187,174),3:(175,159,190)}.items():rgb[water==code]=col
    stops=np.array([[223,237,239],[151,198,219],[73,144,187],[34,94,151],[21,56,108]])
    dd=depth['middle_depth_m'][domain];v=np.clip(dd/230,0,1)*4;lo=np.minimum(v.astype(int),3);f=(v-lo)[:,None];rgb[domain]=np.rint(stops[lo]*(1-f)+stops[lo+1]*f).astype(np.uint8)
    for code in (11,12,13,15):
        mask=features==code;boundary=mask&~ndi.binary_erosion(mask,np.ones((3,3)));rgb[boundary]=(247,244,230)
    a=rgb[y0-oy:y1-oy,x0-ox:x1-ox];im.paste(Image.fromarray(a).resize((mw,mh),Image.Resampling.NEAREST),(mx,my));d=ImageDraw.Draw(im)
    xy=lambda p:(mx+(p[1]-x0)/(x1-x0)*mw,my+(p[0]-y0)/(y1-y0)*mh)
    for row in beds['basins']:
        x,y=xy(row['centre_native_yx']);d.line([(255,y),(x-8,y)],fill='#655741',width=2);d.ellipse((x-4,y-4,x+4,y+4),fill='#f7f5ef')
        d.text((35,y-24),row['label']+'  ~'+str(round(row['design_surface_m']/5)*5)+' m',font=bold(24),fill=ink)
        d.text((35,y+8),f"{round(row['area_km2']/100)*100:,} km2",font=font(21),fill=muted)
    c4=next(r for r in design['proposal'] if r['code']==14);x,y=xy(c4['locator_native_yx']);d.line([(255,y),(x-7,y)],fill='#a56b3b',width=2);d.text((35,y-15),'C4  flowing',font=bold(24),fill='#9c6235')
    for label,p in [('Wuran',(1735,3840)),('Osul',(1480,4170)),('Carrand',(2110,4100))]:d.text(xy(p),label,font=bold(26),fill=ink)
    head=xy(falls['falls']['course_native_yx'][0]);d.line([head,(mx+mw+10,head[1])],fill='#aa5158',width=3);d.text((mx+mw-110,head[1]-60),'Falls head',font=bold(23),fill='#aa5158');d.text((mx+mw-100,head[1]-30),'400 m',font=font(21),fill=ink)
    for a,b in [([1731,4060],[1726,4160]),([1620,4210],[1660,4230]),([1680,4275],[1669,4321]),([1835,4367],[1795,4360]),([1638,4380],[1592,4450])]:
        ax,ay=xy(a);bx,by=xy(b);theta=math.atan2(by-ay,bx-ax);d.line([(ax,ay),(bx,by)],fill='white',width=4);d.polygon([(bx,by),(bx-13*math.cos(theta-.45),by-13*math.sin(theta-.45)),(bx-13*math.cos(theta+.45),by-13*math.sin(theta+.45))],fill='white')
    px=mx+30;py=my+mh-28;length=100/((x1-x0)*dx)*mw;d.line((px,py,px+length,py),fill=ink,width=4);d.text((px,py-27),'100 km',font=font(19),fill=ink)
    d.text((mx+mw-35,my+20),'N',font=bold(24),fill=ink);d.line((mx+mw-25,my+92,mx+mw-25,my+53),fill=ink,width=3);d.polygon([(mx+mw-25,my+45),(mx+mw-32,my+60),(mx+mw-18,my+60)],fill=ink)
    # Full-system locator keeps Saral visible and distinguishes this review area.
    bx,by,bw,bh=1210,166,690,530
    base=np.full((*whole.shape,3),(231,226,210),np.uint8);base[whole>0]=(147,193,203)
    im.paste(Image.fromarray(base).resize((bw,bh),Image.Resampling.NEAREST),(bx,by));del base,whole;d=ImageDraw.Draw(im)
    contextxy=lambda p:(bx+(p[1]-2100)*bw/2760,by+(p[0]-1120)*bh/2304)
    main=next(f for f in saral['features'] if f['id']=='saral.main');key=next(k for k in main if k.startswith('course'));d.line([contextxy(p) for p in main[key]],fill='#a36643',width=3)
    for label,p in [('Saral',(2380,2470)),('Carrand',(2640,4110)),('Wuran',(1610,3660)),('Osul',(1280,3930))]:d.text(contextxy(p),label,font=bold(21),fill=ink)
    a=contextxy([y0,x0]);b=contextxy([y1,x1]);d.rectangle((*a,*b),outline='#aa5158',width=3)
    d.text((bx,by+bh+12),'Whole-system locator; red frame is the detail at left.',font=font(21),fill=muted)
    # Bed families table, rounded deliberately for an art-direction decision.
    ty=785;d.text((1210,ty),'Maximum basin depth below water (m)',font=bold(27),fill=ink)
    cols=[1210,1360,1585,1800];heads=['Basin','Shallower','Middle','Deeper'];colors=[ink,shallow,blue,deep]
    for x,h,c in zip(cols,heads,colors):d.text((x,ty+53),h,font=bold(23),fill=c)
    for j,basin in enumerate(beds['basins']):
        py=ty+95+j*44;d.text((cols[0],py),basin['label'],font=bold(24),fill=ink)
        for k,scenario in enumerate(beds['scenarios']):
            value=next(v for v in scenario['basins'] if v['code']==basin['code'])['maximum_depth_m'];d.text((cols[k+1],py),str(round(value/5)*5),font=font(24),fill=colors[k+1])
    c4s=next(v for v in beds['scenarios'] if v['name']=='middle')['C4_guide_depth_range_m'];d.text((1210,1100),'C4 in the middle family: about 40–50 m along the guide.',font=font(23),fill=ink)
    for j,text in enumerate(['White outlines mark candidate flat-water basin limits.',
                             'They are open-water transitions, without land barriers.',
                             'Blue shading shows the middle bed family.',
                             'Exact valley-mouth depth controls stay unchanged.',
                             'Bank heights and the complete terrain build remain next.']):d.text((1210,1144+j*32),text,font=font(21),fill=muted)
    d.text((35,1300),'Detail map uses a local distance aspect. Darker blue = deeper water. Basin limits now extend to the existing banks.',font=font(21),fill=muted)
    # Four actual cross-sections, horizontal distance calculated at their latitude.
    d.line((35,1350,2145,1350),fill='#c7ceca',width=2);d.text((35,1371),'Across each basin’s widest interior: three bed families under the same water surface',font=bold(27),fill=ink)
    for j,row in enumerate(beds['basins']):
        py,px=np.array(row['centre_native_yx'])-origin;left=int(px);right=int(px)
        while left>0 and domain[py,left-1]:left-=1
        while right+1<domain.shape[1] and domain[py,right+1]:right+=1
        xs=np.arange(left,right+1);latitude=math.radians(t[3]+t[4]*(px+ox)+t[5]*(py+oy));step=world.planet.radius_m*abs(math.radians(t[1]))*math.cos(latitude)/1000;distance=(xs-left)*step
        x0p=65+j*540;x1p=x0p+425;y0p=1470;y1p=1710
        plot=lambda x,z:(x0p+x/max(float(distance[-1]),1)*(x1p-x0p),y0p+z/400*(y1p-y0p))
        d.text((x0p,1430),row['label']+'   '+str(round(row['design_surface_m']/5)*5)+' m surface',font=bold(23),fill=ink)
        for value in (0,100,200,300,400):
            y=plot(0,value)[1];d.line((x0p,y,x1p,y),fill='#d9deda');d.text((x0p-40,y-10),str(value),font=font(17),fill=muted)
        for name,color in [('deeper',deep),('shallower',shallow),('middle',blue)]:
            values=depth[name+'_depth_m'][py,xs];d.line([plot(x,z) for x,z in zip(distance,values)],fill=color,width=4 if name=='middle' else 3)
        d.line((x0p,y0p,x1p,y0p),fill=blue,width=2);d.text((x0p,1725),'0',font=font(18),fill=muted);d.text((x1p-75,1725),str(round(distance[-1]))+' km',font=font(18),fill=muted)
    d.text((35,1773),'Depth below water; vertical scales exaggerated. Sections follow the widest interiors; the deepest points may lie off these lines.',font=font(21),fill=muted)
    d.text((35,1812),'Decision: accept these basin limits and the middle bed family, or choose shallower/deeper beds?',font=bold(25),fill=ink)
    d.text((35,1850),'Illustrative bed scenarios, not measured bathymetry. This review does not select named-lake beds, Saral beds or Falls/estuary beds.',font=font(20),fill=muted)
    plate=report.with_name('CARRAND_CHANNEL_BEDS_REVIEW_v1.png');im.save(plate)
    record=dict(schema='carrand-channel-bed-review-v1',inputs=cfg['inputs'],plate=dict(path=plate.relative_to(ROOT).as_posix(),**file_identity(plate)),
                question='For Carrand’s northern connector, accept the bank-reaching C1/C2/C3/C5 basin limits and the middle bed family (roughly 190–220 m maximum basin depths, C4 about 40–50 m along its guide), or adjust the bed depth?',
                options=['Accept limits and middle beds','Accept limits; shallower beds','Accept limits; deeper beds'],decision_status='awaiting_author_review',
                scope='Candidate basin limits within the existing connected water footprint and northern bed-depth family. Accepted lake levels, Osul shore approach, broad flows, Saral and Falls geography remain in force.',
                terrain_adopted=False)
    dest=report.with_name('CARRAND_CHANNEL_BEDS_REVIEW_v1.json');write_new_json(dest,record)
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),plate=record['plate']))
if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),Path(families.__file__),)))
