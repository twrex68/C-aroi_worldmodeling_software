"""Four individual bed maps, exact saved sections and a whole-system locator."""
from pathlib import Path
import math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_named_lake_beds_review_v2.json'


def worker(report):
    cfg=load_json(PROFILE)
    for ref in cfg['inputs'].values():
        if file_identity(ROOT/ref['path'])['sha256']!=ref['sha256']:raise ValueError('Input identity')
    records=[load_json(ROOT/cfg['inputs'][k]['path']) for k in ['carrand','wuran','osul','saral']]
    world,frame=inv.geometry(load_json(ROOT/records[0]['inputs']['geometry']['path']));t=frame.transform;R=world.planet.radius_m/1000
    with np.load(ROOT/records[0]['inputs']['mask']['path'],allow_pickle=False) as a:whole=a['water_feature_id']
    im=Image.new('RGB',(2800,2660),'#f7f5ec');d=ImageDraw.Draw(im)
    font=lambda n:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n)
    bold=lambda n:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
    ink='#1c3d48';muted='#5a6c70';blue='#246694'
    d.text((45,24),'CARRAND SYSTEM | four individual lake-bed proposals',font=bold(43),fill=ink)
    d.text((45,84),'FOR REVIEW   |   Existing lake levels and shorelines retained   |   Depths measured below each lake surface',font=font(27),fill=muted)
    # This deliberately labelled locator preserves orientation without claiming
    # an equal-distance scale across the full regional geographic canvas.
    lx,ly,lw,lh=45,145,430,275
    mask_image=Image.fromarray(whole).resize((lw,lh),Image.Resampling.NEAREST);m=np.asarray(mask_image)
    rgb=np.full((lh,lw,3),(223,218,198),np.uint8);rgb[(m>0)&(m!=6)]=(149,197,207);im.paste(Image.fromarray(rgb),(lx,ly));d=ImageDraw.Draw(im)
    loc=lambda p:(lx+(p[1]-2100)*lw/2760,ly+(p[0]-1120)*lh/2304)
    saral=load_json(ROOT/cfg['inputs']['saral_route']['path']);main=next(x for x in saral['features'] if x['id']=='saral.main');key=next(k for k in main if k.startswith('course'))
    d.line([loc(p) for p in main[key]],fill='#a16943',width=2)
    for label,p in [('Saral',(2440,2140)),('Carrand',(2700,3950)),('Wuran',(1650,3590)),('Osul',(1340,3940))]:d.text(loc(p),label,font=bold(18),fill=ink)
    d.text((45,424),'Whole-system locator; regional scale',font=font(20),fill=muted)
    tx=560;cols=[tx,tx+245,tx+535,tx+815,tx+1120]
    for x,s in zip(cols,['Lake','Water level m','Mean depth m','Maximum m','Lowest bed m']):d.text((x,150),s,font=bold(25),fill=ink)
    for j,r in enumerate(records):
        values=[r['lake'].title(),f"{r['surface_m']:.0f}",f"{r['mean_depth_m']:,.0f}",f"{r['maximum_depth_m']:,.0f}",f"{r['bed_minimum_m']:,.0f}"]
        for x,s in zip(cols,values):d.text((x,195+j*43),s,font=font(26),fill=ink)
    d.text((2020,150),'DEPTH BELOW WATER',font=bold(26),fill=ink)
    palette=np.array([[211,232,234],[144,197,214],[70,145,181],[31,98,148],[18,58,108]],float)
    def colors(depth):
        q=np.clip(depth/1500,0,1)*4;i=np.minimum(q.astype(int),3);f=(q-i)[...,None]
        return np.rint(palette[i]*(1-f)+palette[i+1]*f).astype(np.uint8)
    bar=np.broadcast_to(colors(np.linspace(0,1500,650)),(34,650,3)).copy();im.paste(Image.fromarray(bar),(2020,200));d=ImageDraw.Draw(im)
    for x,s in [(2020,'0'),(2220,'500'),(2430,'1,000'),(2600,'1,500 m')]:d.text((x,245),s,font=font(22),fill=muted)
    for i,s in enumerate(['Shared depth colours across all four maps.', 'Each map has its own scale; north is up.', 'Negative bed levels are below mean sea level.', 'Brown line: approved Saral course; width pending.']):d.text((2020,290+i*32),s,font=font(22),fill=muted)
    d.line((45,477,2755,477),fill='#c6cdc6',width=2)
    panels=[]
    for j,r in enumerate(records):
        cellx=45+(j%2)*1390;celly=510+(j//2)*985
        d.text((cellx,celly),r['lake'].upper()+'  |  '+f"{r['area_km2']/1e6:.3f} million km2",font=bold(31),fill=ink)
        p=ROOT/r['payload']['path']
        if file_identity(p)['sha256']!=r['payload']['sha256']:raise ValueError('Bed payload identity')
        with np.load(p,allow_pickle=False) as a:y=a['cell_y'];x=a['cell_x'];depth=a['depth_m']
        shape=r['shape'];lo=r['origin_native_yx'];slice_y=int(lo[0]-1120);slice_x=int(lo[1]-2100)
        local=whole[slice_y:slice_y+shape[0],slice_x:slice_x+shape[1]]
        rgb=np.full((*shape,3),(225,219,201),np.uint8);rgb[(local>0)&(local!=r['code'])&(local!=6)]=(169,209,214);rgb[y,x]=colors(depth)
        lat=math.radians(t[3]+t[5]*(lo[0]+shape[0]/2));dx=R*abs(math.radians(t[1]))*math.cos(lat);dy=R*abs(math.radians(t[5]))
        ppk=min(665/(shape[1]*dx),740/(shape[0]*dy));mw=max(1,round(shape[1]*dx*ppk));mh=max(1,round(shape[0]*dy*ppk));mx=cellx+(665-mw)//2;my=celly+66+(740-mh)//2
        panel=Image.fromarray(rgb).resize((mw,mh),Image.Resampling.NEAREST)
        if r['lake'] in ['saral','carrand']:
            pd=ImageDraw.Draw(panel);pd.line([((p[1]-lo[1])/shape[1]*mw,(p[0]-lo[0])/shape[0]*mh) for p in main[key]],fill='#a16943',width=2)
        im.paste(panel,(mx,my));d=ImageDraw.Draw(im)
        d.rectangle((mx,my,mx+mw,my+mh),outline='#9cacaa',width=2)
        # The section row is an exact native line through the deepest point.
        section=r['section'];sy=my+(section['native_y']-lo[0]+.5)/shape[0]*mh
        sx0=mx+(section['native_x_range'][0]-lo[1]+.5)/shape[1]*mw;sx1=mx+(section['native_x_range'][1]-lo[1]+.5)/shape[1]*mw
        d.line((sx0,sy,sx1,sy),fill='#f1d17b',width=3);d.text((sx0,sy-26),'A',font=bold(21),fill='#fff4cb');d.text((sx1-15,sy-26),'B',font=bold(21),fill='#fff4cb')
        length=500 if r['lake']=='carrand' else 100;sx=cellx+45;sy=celly+850
        d.line((sx,sy,sx+length*ppk,sy),fill=ink,width=4)
        for val in [0,length/2,length]:xx=sx+val*ppk;d.line((xx,sy-7,xx,sy+7),fill=ink,width=3);d.text((xx-8,sy+13),str(int(val)),font=font(19),fill=muted)
        d.text((sx+length*ppk+55,sy+11),'km',font=font(20),fill=muted)
        d.text((cellx+45,celly+905),'Map scale at lake centre latitude',font=font(20),fill=muted)
        nx=mx+mw-27;ny=my+33;d.line((nx,ny+55,nx,ny+9),fill=ink,width=3);d.polygon([(nx,ny),(nx-8,ny+17),(nx+8,ny+17)],fill=ink);d.text((nx-9,ny-26),'N',font=bold(21),fill=ink)
        # All sections share a 0-1600 m vertical depth scale.
        px=cellx+760;py=celly+125;pw=520;ph=365;distance=np.array(section['distance_km']);ds=np.array(section['depth_m']);length_section=float(distance[-1]);plot=lambda a,b:(px+a/max(length_section,1)*pw,py+b/1600*ph)
        d.text((px,celly+72),'A-B | through deepest interior',font=bold(24),fill=ink)
        for val in [0,400,800,1200,1600]:yy=plot(0,val)[1];d.line((px,yy,px+pw,yy),fill='#d3dcd9',width=1);d.text((px-58,yy-12),str(val),font=font(19),fill=muted)
        poly=[plot(0,0),*[plot(a,b) for a,b in zip(distance,ds)],plot(length_section,0)];d.polygon(poly,fill='#c8e0e7');d.line([plot(a,b) for a,b in zip(distance,ds)],fill=blue,width=4);d.line((px,py,px+pw,py),fill='#3f879c',width=3)
        d.text((px,py+ph+13),'A  0',font=font(20),fill=muted);d.text((px+pw-135,py+ph+13),f'{length_section:.0f} km  B',font=font(20),fill=muted)
        d.text((px,py+ph+57),'Depth in metres; vertical scale exaggerated',font=font(20),fill=muted)
        lines=[f"Mean {r['mean_depth_m']:.0f} m   |   Maximum {r['maximum_depth_m']:.0f} m",f"Water surface: {r['surface_m']:.0f} m above mean sea",f"Lowest bed: {r['bed_minimum_m']:.0f} m relative to mean sea"]
        if r['lake']=='carrand':lines+=['700 / 1,500 m carries the earlier depth reference.', 'Outlet blends into the selected northern bed.']
        elif r['lake']=='wuran':lines+=['500 m mean carries the earlier reference.', '1,100 m maximum is a new proposal.']
        elif r['lake']=='osul':lines+=['500 m mean carries the earlier reference.', '1,300 m maximum is a new proposal.', 'All 28 authored mouth depths are retained.']
        else:lines+=['300 / 800 m is a new proposal.', 'Saral canyon sections remain to be fitted.']
        for i,s in enumerate(lines):d.text((px-30,celly+670+i*36),s,font=font(22),fill=ink if i==0 else muted)
        panels.append(dict(lake=r['lake'],map_rect_px=[mx,my,mw,mh],native_origin_yx=lo,native_shape=shape,local_scale_km_per_px=1/ppk,section=section['axis']))
        del rgb
    d.line((45,2480,2755,2480),fill='#c6cdc6',width=2)
    d.text((45,2500),'Decision: accept these four lake-bed shapes and depths, or adjust individual lakes?',font=bold(29),fill=ink)
    d.text((45,2547),'Illustrative designed beds, informed by coast geometry and inherited shore relief. Internal basin shapes are proposals, not measured bathymetry.',font=font(23),fill=muted)
    d.text((45,2582),'Approved lake surfaces, inland shore grades, northern beds, Falls and break islands remain unchanged. Hydrology has not been computed.',font=font(23),fill=muted)
    plate=report.with_name('CARRAND_NAMED_LAKE_BEDS_REVIEW_v2.png');im.save(plate)
    result=dict(schema='carrand-named-lake-bed-review-v2',inputs=cfg['inputs'],plate=dict(path=plate.relative_to(ROOT).as_posix(),**file_identity(plate)),question=cfg['question'],options=['Accept proposed lake beds','Adjust lake depths or shape'],scope=cfg['scope'],map_panels=panels,depth_reference='Each individual lake water surface; absolute water/bed levels use planet mean sea level.',historical_basis='R11 Carrand 700/1500 m and northern means 500 m are carried as proposed targets on the new separated lake geometry. Current relief-method notes classify those earlier values as historical, so this plate explicitly asks acceptance of the new bed design.',new_targets='Wuran maximum 1100 m, Osul maximum 1300 m, Saral mean 300 m and maximum 800 m.',bed_design_approved=False,terrain_adopted=False,hydrology_computed=False)
    dest=report.with_name('CARRAND_NAMED_LAKE_BEDS_REVIEW_v2.json');write_new_json(dest,result)
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),plate=result['plate']))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
