"""Scientific review plate: approved widths, proposed bed and water profiles."""
from pathlib import Path
import math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_falls_bed_review_v1.json'

def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    def pack(j):
        p=ROOT/j['payload']['path']
        if file_identity(p)['sha256']!=j['payload']['sha256']:raise ValueError('Payload')
        with np.load(p,allow_pickle=False) as a:return {k:a[k] for k in a.files}
    design=load_json(paths['design']);a=pack(design);sens=load_json(paths['sensitivity']);b=pack(sens);falls=load_json(paths['falls'])
    world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform
    with np.load(paths['patch'],allow_pickle=False) as f:wet=f['wet_after']
    po=falls['patch']['native_origin_yx'];box=falls['falls']['registered_bbox']
    font=lambda n:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n)
    bold=lambda n:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
    im=Image.new('RGB',(2400,1840),'#f7f5ef');d=ImageDraw.Draw(im);ink='#173d47';muted='#536a6e';blue='#207caa';bedcol='#77523e';cols=['#bc7635','#b94e54','#8265a4','#42998e','#3776aa']
    d.text((40,24),'CARRAND FALLS | five drops, flowing reaches and plunge pools',font=bold(38),fill=ink)
    d.text((40,84),'BED DESIGN REVIEW   Approved fronts and widths retained. Northern middle beds remain selected.',font=font(27),fill=muted)
    d.text((40,124),'The new depths below are illustrative design choices; the shaded range is sensitivity, not measured uncertainty.',font=font(24),fill=muted)
    # A local map with honest physical aspect, native banks and fine bed overlay.
    y0,y1,x0,x1=1535,1600,4548,4636;mh=740;my=220;mx=55
    lat=math.radians(t[3]+t[5]*(y0+y1)/2);km_y=world.planet.radius_m*abs(math.radians(t[5]))/1000;km_x=world.planet.radius_m*abs(math.radians(t[1]))*math.cos(lat)/1000;mw=round((x1-x0)*km_x/((y1-y0)*km_y)*mh)
    py=y0+(np.arange(mh)+.5)*(y1-y0)/mh;px=x0+(np.arange(mw)+.5)*(x1-x0)/mw
    native=wet[np.floor(py[:,None]+.5).astype(int)-po[0],np.floor(px[None,:]+.5).astype(int)-po[1]]
    rgb=np.full((mh,mw,3),(225,220,203),np.uint8);rgb[native]=(144,195,204)
    origin=a['fine_origin_native_yx'];step=a['fine_step_native_yx'];iy=np.rint((py-origin[0])/step[0]).astype(int);ix=np.rint((px-origin[1])/step[1]).astype(int)
    inside=(iy[:,None]>=0)&(iy[:,None]<a['wet'].shape[0])&(ix[None,:]>=0)&(ix[None,:]<a['wet'].shape[1]);iy=np.clip(iy,0,a['wet'].shape[0]-1);ix=np.clip(ix,0,a['wet'].shape[1]-1)
    dep=a['depth_m'][iy[:,None],ix[None,:]];inside &= np.isfinite(dep);v=np.clip(np.nan_to_num(dep)/90,0,1)
    light=np.array([181,216,220]);dark=np.array([26,76,116]);color=(light[None,None,:]*(1-v[:,:,None])+dark[None,None,:]*v[:,:,None]).astype(np.uint8);rgb[inside]=color[inside]
    im.paste(Image.fromarray(rgb),(mx,my));d=ImageDraw.Draw(im);xy=lambda p:(mx+(p[1]-x0)/(x1-x0)*mw,my+(p[0]-y0)/(y1-y0)*mh)
    d.text((mx,my-42),'Open channel and proposed bed depths',font=bold(25),fill=ink)
    d.rectangle((*xy([box['y0'],box['x0']]),*xy([box['y1'],box['x1']])),outline='#ac7770',width=2)
    for row,col in zip(design['fronts'],cols):
        for p,q in a[row['id']+'_segments_native_yx']:d.line([xy(p),xy(q)],fill=col,width=4)
    d.line([xy(p) for p in falls['falls']['course_native_yx']],fill='white',width=2)
    for row,col in zip(design['fronts'][:2],cols[:2]):
        x,y=xy(row['native_yx']);d.ellipse((x-12,y-12,x+12,y+12),fill=col,outline='white',width=2);d.text((x-6,y-11),row['id'][-1],font=bold(19),fill='white')
    x,y=xy(design['fronts'][3]['native_yx']);d.line((x,y,x+10,y+65),fill='white',width=2);d.text((x-55,y+75),'3 / 4 / 5',font=bold(24),fill=ink)
    d.text((mx+12,my+480),'Open approach',font=bold(22),fill=ink);d.text((mx+mw-220,my+18),'North to estuary',font=bold(21),fill=ink)
    ax,ay=xy([1550,4624]);d.line((ax,ay+60,ax,ay),fill=ink,width=3);d.polygon([(ax,ay),(ax-7,ay+14),(ax+7,ay+14)],fill=ink);d.text((ax+13,ay+8),'N',font=bold(20),fill=ink)
    for k in range(250):
        q=k/249;c=tuple(np.rint(light*(1-q)+dark*q).astype(int));d.line((mx+k,my+mh+28,mx+k,my+mh+47),fill=c,width=1)
    d.text((mx,my+mh+55),'0',font=font(20),fill=muted);d.text((mx+195,my+mh+55),'90 m deep',font=font(20),fill=muted)
    # Whole-system locator fulfils the context requirement for local plates.
    bx,by,bw,bh=670,220,655,410
    with np.load(paths['whole_mask'],allow_pickle=False) as f:whole=f['water_feature_id']
    base=np.full((*whole.shape,3),(232,227,212),np.uint8);base[whole>0]=(140,191,203);im.paste(Image.fromarray(base).resize((bw,bh),Image.Resampling.NEAREST),(bx,by));del base,whole;d=ImageDraw.Draw(im)
    loc=lambda p:(bx+(p[1]-2100)*bw/2760,by+(p[0]-1120)*bh/2304)
    saral=load_json(paths['saral']);main=next(f for f in saral['features'] if f['id']=='saral.main');key=next(k for k in main if k.startswith('course'));d.line([loc(p) for p in main[key]],fill='#a56946',width=3)
    for name,p in [('Saral',(2380,2390)),('Carrand',(2760,4080)),('Wuran',(1610,3570)),('Osul',(1250,3890))]:d.text(loc(p),name,font=bold(22),fill=ink)
    x,y=loc(design['fronts'][0]['native_yx']);d.ellipse((x-12,y-12,x+12,y+12),outline='#ad5156',width=3);d.text((x-110,y-43),'Falls',font=bold(23),fill='#ad5156')
    d.text((bx,by-42),'Connected-system locator',font=bold(25),fill=ink)
    d.text((bx,by+bh+16),'Individual lakes and their selected levels retained.',font=font(23),fill=muted)
    d.text((670,716),'What this design adds',font=bold(28),fill=ink)
    lines=['Five steep faces: about 147, 118, 59, 39 and 29 m.',
           '392 m in falls + 8 m along flowing reaches = 400 m.',
           'Long run-outs after Falls 1 and 2; compact lower triad.',
           'Pools recover to shallower beds before the next lip.',
           'No dry divider or reinstated retaining barrier.']
    for j,line in enumerate(lines):d.text((670,766+j*37),line,font=font(24),fill=ink if j==1 else muted)
    # Explicit numerical table distinguishes physical fronts from new pool beds.
    tx,ty=1440,183;d.text((tx,ty),'Approved fronts / proposed vertical design',font=bold(28),fill=ink)
    ty+=67
    for x,label in [(tx,'Fall'),(tx+100,'Front km'),(tx+290,'Drop m'),(tx+470,'Pool depth m')]:d.text((x,ty),label,font=bold(24),fill=ink)
    middle=next(r for r in sens['families'] if r['id']=='middle')
    for j,(r,pool,col) in enumerate(zip(design['fronts'],middle['pool_maxima'],cols)):
        y=ty+50+j*64;d.line((tx,y+12,tx+34,y+12),fill=col,width=5);d.text((tx+45,y),r['id'][-1],font=bold(25),fill=ink)
        for x,value in [(tx+117,round(r['approved_front_length_km'])),(tx+304,round(r['fall_drop_m'])),(tx+507,round(pool['maximum_raster_depth_m']))]:d.text((x,y),str(value),font=font(25),fill=ink)
    d.text((tx,650),'Pool depths are maximum values across the fine grid.',font=font(22),fill=muted)
    d.text((tx,687),'Near-bank depths and guide-section depths vary.',font=font(22),fill=muted)
    d.text((tx,749),'Depth sensitivity for these Falls only',font=bold(27),fill=ink)
    for j,r in enumerate(sens['families']):d.text((tx,799+j*42),f"{r['id'].capitalize():11s}   deepest pool ~{round(r['maximum_depth_m'])} m",font=font(25),fill=ink)
    d.text((tx,949),'The northern middle bed choice stays unchanged.',font=bold(22),fill=ink)
    # Actual course sections use analytic faces and physical horizontal distance.
    sg=b['section_chainage_km'];sw=b['section_water_surface_m'];beds={k:b['section_'+k+'_bed_m'] for k in ['shallower','middle','deeper']}
    def chart(rect,xlim,ylim,title,ticksx,ticksy,labels=True):
        x,y,w,h=rect;d.text((x,y-53),title,font=bold(28),fill=ink);pos=lambda xx,yy:(x+(xx-xlim[0])/(xlim[1]-xlim[0])*w,y+h-(yy-ylim[0])/(ylim[1]-ylim[0])*h)
        for v in ticksx:
            xx,_=pos(v,ylim[0]);d.line((xx,y,xx,y+h),fill='#dce0d9',width=1);d.text((xx-12,y+h+10),str(v),font=font(21),fill=muted)
        for v in ticksy:
            _,yy=pos(xlim[0],v);d.line((x,yy,x+w,yy),fill='#dce0d9',width=1);d.text((x-50,yy-12),str(v),font=font(21),fill=muted)
        mask=(sg>=xlim[0])&(sg<=xlim[1]);xx=sg[mask];wa=sw[mask];bb={k:v[mask] for k,v in beds.items()}
        # Fill sensitivity behind the baseline water column.
        d.polygon([pos(i,j) for i,j in zip(xx,bb['shallower'])]+[pos(i,j) for i,j in zip(xx[::-1],bb['deeper'][::-1])],fill='#e5d6c3')
        d.polygon([pos(i,j) for i,j in zip(xx,wa)]+[pos(i,j) for i,j in zip(xx[::-1],bb['middle'][::-1])],fill='#c4e3eb')
        d.line([pos(i,j) for i,j in zip(xx,wa)],fill=blue,width=3);d.line([pos(i,j) for i,j in zip(xx,bb['middle'])],fill=bedcol,width=3)
        d.rectangle((x,y,x+w,y+h),outline='#788c8d',width=1)
        for r,col in zip(design['fronts'],cols):
            if xlim[0]<r['chainage_km']<xlim[1]:
                xx,_=pos(r['chainage_km'],ylim[1]);d.line((xx,y,xx,y+18),fill=col,width=4);d.text((xx-7,y+22),r['id'][-1],font=bold(23),fill=col)
        d.text((x+20,y+h+45),'Distance along the guide (km)',font=font(22),fill=muted)
    chart((95,1145,1390,405),(0,float(sg[-1])),(-90,430),'Full guide: separate water surface and submerged bed',[0,10,20,30,40],[-50,0,100,200,300,400])
    chart((1640,1145,670,405),(37,43),(-70,160),'Falls 3-5: lower cascade detail',[37,38,39,40,41,42,43],[-50,0,50,100,150])
    d.text((42,1070),'Height (m)',font=font(21),fill=muted)
    for x,col,label in [(90,blue,'Water surface'),(385,bedcol,'Base bed'),(640,'#d8c1a3','Depth sensitivity')]:d.line((x,1660,x+50,1660),fill=col,width=5);d.text((x+65,1645),label,font=font(24),fill=ink)
    d.text((1120,1645),'Vertical scale exaggerated; schematic mean-sea outlet is 0 m.',font=font(23),fill=muted)
    d.text((42,1710),'Review: keep this Falls profile and base pool depths, or use the shallower / deeper sensitivity family?',font=bold(28),fill=ink)
    d.text((42,1760),'New bed design only. Fronts, widths and northern middle beds are already approved. Final terrain joins, tides, flows and salinity remain to be solved.',font=font(23),fill=muted)
    d.text((42,1800),'Fine map cells are about 0.28 x 0.13 km; vertical faces are retained analytically. This plate is not finished terrain adoption.',font=font(21),fill=muted)
    plate=report.with_name('CARRAND_FALLS_BED_REVIEW_v1.png');im.save(plate)
    question='For the new Carrand Falls bed design, keep the five-drop profile shown (392 m in falls plus 8 m through flowing reaches) with base pools up to about 82 m deep, or use the shallower/deeper depth family? The approved fronts, widths and northern middle beds stay fixed.'
    dest=report.with_name('CARRAND_FALLS_BED_REVIEW_v1.json');record=dict(schema='carrand-falls-bed-review-v1',inputs=cfg['inputs'],plate=dict(path=plate.relative_to(ROOT).as_posix(),**file_identity(plate)),question=question,options=['Keep profile and base pools','Same profile; shallower pools','Same profile; deeper pools'],decision_status='awaiting_author_review',scope='New Falls vertical profile, lip and plunge-pool bed design within the accepted full-channel fronts. Does not reopen approved widths, northern middle beds, named-lake levels or geography. Illustrative depth family selection, not hydraulics or finished terrain.',terrain_adopted=False)
    write_new_json(dest,record);write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),plate=record['plate']))

if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
