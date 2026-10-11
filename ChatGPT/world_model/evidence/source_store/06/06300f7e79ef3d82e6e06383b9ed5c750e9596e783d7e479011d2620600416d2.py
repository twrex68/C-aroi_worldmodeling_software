"""Georeferenced island review plates from saved candidate geometry and terrain.

Spherical azimuthal-equidistant mapping gives radial distances from the approved
Falls course head. Source relief is contextual, while approved bed/crest controls
are explicit separate layers. Row rendering respects the bounded host policy.
"""
from pathlib import Path
import math
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw,ImageFont
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_break_island_render_v2.json'

def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    approval=load_json(paths['bed_approval']);design=load_json(paths['design']);falls=load_json(paths['falls']);front=load_json(paths['fronts'])
    if not approval['approved'] or approval['bed_design']!=cfg['inputs']['design'] or approval['selected_family']!='middle':raise ValueError('Bed approval mismatch')
    pp=ROOT/design['payload']['path']
    if file_identity(pp)['sha256']!=design['payload']['sha256']:raise ValueError('Changed bed payload')
    with np.load(pp,allow_pickle=False) as f:a={k:f[k] for k in f.files}
    with np.load(paths['source_view'],allow_pickle=False) as f:z=f['baseline_z'].astype(float)
    with np.load(paths['patch'],allow_pickle=False) as f:wet=f['wet_after']
    po=np.array(falls['patch']['native_origin_yx']);fo=a['fine_origin_native_yx'];fs=a['fine_step_native_yx']
    world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform;radius=world.planet.radius_m/1000
    head=np.array(falls['falls']['course_native_yx'][0]);lat0=math.radians(t[3]+t[4]*head[1]+t[5]*head[0]);lon0=math.radians(t[0]+t[1]*head[1]+t[2]*head[0]);sl0,cl0=math.sin(lat0),math.cos(lat0)
    def project(p):
        p=np.asarray(p);lat=np.radians(t[3]+t[4]*p[...,1]+t[5]*p[...,0]);dl=np.radians(t[0]+t[1]*p[...,1]+t[2]*p[...,0])-lon0
        cosc=np.clip(sl0*np.sin(lat)+cl0*np.cos(lat)*np.cos(dl),-1,1);c=np.arccos(cosc);k=np.ones_like(c);np.divide(c,np.sin(c),out=k,where=c>1e-12)
        return np.stack([radius*k*np.cos(lat)*np.sin(dl),radius*k*(cl0*np.sin(lat)-sl0*np.cos(lat)*np.cos(dl))],axis=-1)
    inverse_affine=np.linalg.inv(np.array([[t[2],t[1]],[t[5],t[4]]]))
    def unproject(e,n):
        r=np.hypot(e,n);c=r/radius;sn=np.sin(c);co=np.cos(c);nr=np.zeros_like(r);er=np.zeros_like(r);np.divide(n,r,out=nr,where=r>0);np.divide(e,r,out=er,where=r>0)
        lat=np.arcsin(np.clip(co*sl0+nr*sn*cl0,-1,1));lon=lon0+np.arctan2(er*sn,r*0+cl0*co-nr*sl0*sn)
        q=inverse_affine@np.stack([np.degrees(lon)-t[0],np.degrees(lat)-t[3]],axis=0).reshape(2,-1)
        return q.reshape((2,*r.shape))
    # Source-only land shading; fill water for differentiation so old water
    # datums and the removed strip cannot manufacture false coastal ridges.
    _,nearest=ndi.distance_transform_edt(wet,return_indices=True);landfill=z[nearest[0],nearest[1]];smooth=ndi.gaussian_filter(landfill,.65)
    km_y=inv.length_km([head,head+[1,0]],world,frame);km_x=inv.length_km([head,head+[0,1]],world,frame)
    gy,gx=np.gradient(smooth,km_y*1000,km_x*1000);nz=1/np.sqrt(1+25*(gx*gx+gy*gy));shade=np.clip((-.6*gx*5+.6*gy*5+.64)*nz,.12,1);shade=.68+.34*shade
    palette=np.array([[224,217,188],[173,181,137],[123,145,113],[119,122,103],[169,160,143]],float);stops=np.array([0,300,700,1300,2500.])
    landrgb=np.stack([np.interp(smooth,stops,palette[:,i]) for i in range(3)],axis=-1)*shade[:,:,None];landrgb=np.clip(landrgb,0,255).astype(np.uint8)
    del z,nearest,landfill,smooth,gy,gx,nz,shade
    island_design=load_json(paths['islands']);ip=ROOT/island_design['payload']['path']
    if file_identity(ip)['sha256']!=island_design['payload']['sha256']:raise ValueError('Island payload')
    with np.load(ip,allow_pickle=False) as data:island_arrays={k:data[k] for k in data.files}
    island_rgb={}
    for row in island_design['islands']:
        ident=row['id'];mask=island_arrays[ident+'_land'];height=island_arrays[ident+'_terrain_m'];_,nn=ndi.distance_transform_edt(~mask,return_indices=True);hh=height[nn[0],nn[1]];gy,gx=np.gradient(hh,row['grid_step_km']*1000)
        light=np.clip((.78-1.5*gx+1.5*gy)/np.sqrt(1+2.25*(gx*gx+gy*gy)),.35,1.12);relative=hh-row['upstream_water_datum_m']
        pal=np.array([[229,214,166],[150,175,112],[102,143,86],[91,125,82],[117,122,101],[171,166,149]],float);stop=[0,15,55,120,240,420]
        colors=np.stack([np.interp(relative,stop,pal[:,i]) for i in range(3)],axis=-1);island_rgb[ident]=np.clip(colors*light[:,:,None],0,255).astype(np.uint8)
    for row in design['fronts']:
        en=island_arrays[row['id']+'_remaining_segments_en_km'];a[row['id']+'_segments_native_yx']=np.moveaxis(unproject(en[:,:,0],en[:,:,1]),0,-1)
    # Bed relief highlights: exact approved elevation field, not generated land.
    b=a['bed_elevation_m'];finewet=a['wet'];_,near=ndi.distance_transform_edt(~finewet,return_indices=True);bf=b[near[0],near[1]];by,bx=np.gradient(bf,km_y*fs[0]*1000,km_x*fs[1]*1000);bshade=np.clip(.87+1.6*(by-bx),.63,1.11)
    font=lambda n:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n);bold=lambda n:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
    im=Image.new('RGB',tuple(cfg['plate_size_px']),'#f7f5ec');d=ImageDraw.Draw(im);ink='#193d47';muted='#53676b';cols=['#b85e18','#ae3351','#774798','#187f73','#285faf']
    title='CARRAND FALLS | break-island design for review'
    d.text((40,25),title,font=bold(40),fill=ink);d.text((40,86),'Ten author-marked islands   |   Proposed natural coasts and terrain   |   North up',font=font(27),fill=muted)
    d.text((40,129),'Mean heights: 25 m small / 80 m larger / 100 m largest, above each island’s upstream water level.',font=font(25),fill=muted)
    main=(100,270,1344,2496);detail=(1590,290,850,935)
    bounds=cfg['main_bounds_east_north_km'];db=cfg['detail_bounds_east_north_km']
    drawing_stats=[]
    def render_map(rect,bounds):
        x,y,w,h=rect;e0,e1,n0,n1=bounds
        if abs(w/(e1-e0)-h/(n1-n0))>1e-9:raise ValueError('Map aspect is not metric')
        for start in range(0,h,64):
            count=min(64,h-start);ee=np.broadcast_to(e0+(np.arange(w)[None,:]+.5)*(e1-e0)/w,(count,w));nn=np.broadcast_to(n1-(np.arange(start,start+count)[:,None]+.5)*(n1-n0)/h,(count,w));qy,qx=unproject(ee,nn)
            sy=np.rint(qy).astype(int)-po[0];sx=np.rint(qx).astype(int)-po[1]
            if sy.min()<0 or sx.min()<0 or sy.max()>=wet.shape[0] or sx.max()>=wet.shape[1]:raise ValueError('Context crop insufficient')
            water=wet[sy,sx];context_coords=np.stack([qy-po[0],qx-po[1]])
            rgb=np.stack([ndi.map_coordinates(landrgb[:,:,i],context_coords,order=1,mode='nearest') for i in range(3)],axis=-1);rgb[water]=(156,207,215)
            fy=(qy-fo[0])/fs[0];fx=(qx-fo[1])/fs[1];inside=(fy>=0)&(fx>=0)&(fy<a['wet'].shape[0]-1)&(fx<a['wet'].shape[1]-1)&water
            coords=np.stack([np.clip(fy,0,a['wet'].shape[0]-1),np.clip(fx,0,a['wet'].shape[1]-1)])
            # Nearest membership avoids bleeding values across a dry bank;
            # field interpolation only uses the existing finite neighbours.
            fw=ndi.map_coordinates(finewet.astype(np.uint8),coords,order=0,mode='nearest')>0;inside&=fw
            depth=ndi.map_coordinates(np.nan_to_num(a['depth_m'],nan=0),coords,order=1,mode='nearest');sh=ndi.map_coordinates(bshade,coords,order=1,mode='nearest')
            v=np.clip(depth/90,0,1);light=np.array([188,222,222]);dark=np.array([52,114,145]);blue=(light[None,None,:]*(1-v[:,:,None])+dark[None,None,:]*v[:,:,None])*sh[:,:,None]
            # Display-only fade at data-coverage edges prevents a rectangular
            # colour boundary from reading as an invented ridge or barrier.
            edge=np.minimum(np.minimum(fy,a['wet'].shape[0]-1-fy)*km_y*fs[0],np.minimum(fx,a['wet'].shape[1]-1-fx)*km_x*fs[1])
            blend=np.clip(edge/cfg['water_edge_shading_fade_km'],0,1);blend=blend*blend*(3-2*blend)
            blue=blue*blend[:,:,None]+np.array([156,207,215])[None,None,:]*(1-blend[:,:,None])
            rgb[inside]=np.clip(blue[inside],0,255).astype(np.uint8)
            for row in island_design['islands']:
                ident=row['id'];low=row['native_grid_origin_east_north_km'];ss=row['grid_step_km'];mask=island_arrays[ident+'_land'];ix=np.floor((ee-low[0])/ss).astype(int);iy=np.floor((nn-low[1])/ss).astype(int);valid=(ix>=0)&(iy>=0)&(ix<mask.shape[1])&(iy<mask.shape[0]);hit=np.zeros(ee.shape,bool);hit[valid]=mask[iy[valid],ix[valid]];rgb[hit]=island_rgb[ident][iy[hit],ix[hit]]
            im.paste(Image.fromarray(rgb),(x,y+start))
        drawing_stats.append(dict(rect_px=rect,bounds_east_north_km=bounds,pixels_per_km=w/(e1-e0)))
    render_map(main,bounds);render_map(detail,db);d=ImageDraw.Draw(im)
    def xy(p,rect,bounds):
        e,n=project(p);x,y,w,h=rect;e0,e1,n0,n1=bounds;return (float(x+(e-e0)/(e1-e0)*w),float(y+(n1-n)/(n1-n0)*h))
    def grid(rect,bb,interval,labels):
        x,y,w,h=rect;e0,e1,n0,n1=bb
        for e in np.arange(math.ceil(e0/interval)*interval,e1+.01,interval):
            xx=x+(e-e0)/(e1-e0)*w;d.line((xx,y,xx,y+h),fill='#a7bfc1',width=1)
            if labels and (interval==5 or int(e)%2==0):d.text((xx-17,y-32),str(int(e)),font=font(21),fill=muted)
        for n in np.arange(math.ceil(n0/interval)*interval,n1+.01,interval):
            yy=y+(n1-n)/(n1-n0)*h;d.line((x,yy,x+w,yy),fill='#a7bfc1',width=1)
            if labels and (interval==5 or int(n)%2==0):d.text((x-57,yy-13),str(int(n)),font=font(21),fill=muted)
        d.rectangle((x,y,x+w,y+h),outline=ink,width=2)
    grid(main,bounds,5,True);grid(detail,db,1,True)
    d.text((100,201),'FULL FALLS ZONE  |  5 km grid',font=bold(27),fill=ink);d.text((1590,209),'FALLS 3\u20135 DETAIL  |  1 km grid',font=bold(27),fill=ink)
    def lines(rect,bb,clean=False):
        x,y,w,h=rect;e0,e1,n0,n1=bb
        # Draw into the map crop so all strokes are clipped to the neatline.
        layer=im.crop((x,y,x+w,y+h));ld=ImageDraw.Draw(layer)
        for row,col in zip(design['fronts'],cols):
            seg=a[row['id']+'_segments_native_yx']
            for p,q in seg:
                ax,ay=xy(p,rect,bb);bx,by=xy(q,rect,bb);ld.line((ax-x,ay-y,bx-x,by-y),fill='#fff9d8',width=8 if not clean else 6);ld.line((ax-x,ay-y,bx-x,by-y),fill=col,width=4 if not clean else 3)
        im.paste(layer,(x,y));del layer
    lines(main,bounds);lines(detail,db);d=ImageDraw.Draw(im)
    def island_lines(rect,bb,label=True):
        x,y,w,h=rect;e0,e1,n0,n1=bb;dd=ImageDraw.Draw(im)
        def pos(p):return (x+(p[0]-e0)/(e1-e0)*w,y+(n1-p[1])/(n1-n0)*h)
        for row in island_design['islands']:
            coast=np.array(row['coast_east_north_km']);kinds=row['coast_kind'];col={1:'#e6c46b',2:'#735441',3:'#9c433b'}
            for i in range(len(coast)):
                p0,p1=coast[i],coast[(i+1)%len(coast)]
                if min(p0[0],p1[0])>=e0 and max(p0[0],p1[0])<=e1 and min(p0[1],p1[1])>=n0 and max(p0[1],p1[1])<=n1:dd.line([pos(p0),pos(p1)],fill=col[kinds[i]],width=3 if kinds[i] in [1,3] else 2)
            centre=np.array(row['centroid_east_north_km']);px,py=pos(centre)
            if label and x+20<px<x+w-20 and y+20<py<y+h-20 and not (rect==main and row['source_panel']==1):
                ident=row['id'];dx=0;dy=0
                if row['size_class']=='small':dx=90 if ident!='BI10' else -155;dy=20 if ident=='BI10' else -20;dd.line((px,py,px+dx,py+dy),fill=ink,width=2)
                dd.text((px+dx-32,py+dy-15),ident,font=bold(24),fill=ink,stroke_width=2,stroke_fill='#f9f6e9');dd.text((px+dx-32,py+dy+14),str(row['target_mean_above_upstream_m'])+' m mean',font=font(20),fill=ink,stroke_width=2,stroke_fill='#f9f6e9')
            for peak in row['mountains']:
                px,py=pos(peak['east_north_km'])
                if x+10<px<x+w-10 and y+20<py<y+h-30:
                    dd.polygon([(px,py-9),(px-9,py+7),(px+9,py+7)],fill='#3a3840',outline='#fff8df');dd.text((px+14,py-13),f"+{peak['above_upstream_water_m']:.0f} m",font=bold(22),fill=ink,stroke_width=2,stroke_fill='#f9f6e9')
    island_lines(main,bounds);island_lines(detail,db)
    # Full unobstructed version for drawing is saved before course/distance labels.
    clean=im.copy()
    # Main guide: chainages at 5 km intervals, exact physical arc lengths.
    course=np.array(falls['falls']['course_native_yx']);arc=np.r_[0,np.cumsum([inv.length_km([course[i-1],course[i]],world,frame) for i in range(1,len(course))])]
    for rect,bb in [(main,bounds),(detail,db)]:
        x,y,w,h=rect;layer=im.crop((x,y,x+w,y+h));ld=ImageDraw.Draw(layer)
        pix=[xy(p,rect,bb) for p in course];ld.line([(px-x,py-y) for px,py in pix],fill='#fdfbf1',width=3)
        for station in np.arange(0,arc[-1]+.01,5):
            p=np.array([np.interp(station,arc,course[:,0]),np.interp(station,arc,course[:,1])]);px,py=xy(p,rect,bb)
            if x+22<px<x+w-22 and y+30<py<y+h-55:
                ld.ellipse((px-x-5,py-y-5,px-x+5,py-y+5),fill='#fffdf0',outline=ink,width=1);ld.text((px-x-15,py-y+12),f'{station:g}',font=bold(22),fill=ink,stroke_width=2,stroke_fill='#f7f5ec')
        for row,col in zip(design['fronts'],cols):
            px,py=xy(row['native_yx'],rect,bb)
            if x<px<x+w and y<py<y+h:
                if rect==main and row['id'] in ['fall.3','fall.4','fall.5']:
                    ld.ellipse((px-x-4,py-y-4,px-x+4,py-y+4),fill=col)
                    continue
                ld.ellipse((px-x-15,py-y-15,px-x+15,py-y+15),fill=col,outline='#fff9dd',width=3);ld.text((px-x-8,py-y-13),row['id'][-1],font=bold(23),fill='white')
        im.paste(layer,(x,y));del layer
    d=ImageDraw.Draw(im)
    # Label first two crests away from water; the triad is labelled in the inset.
    for row,col in zip(design['fronts'][:2],cols):
        px,py=xy(row['native_yx'],main,bounds);d.text((px-225,py-67),'RIDGE '+row['id'][-1],font=bold(28),fill=col,stroke_width=2,stroke_fill='#fff9ee');d.line((px-80,py-32,px-15,py-7),fill=col,width=2)
    e0,e1,n0,n1=db;x,y,w,h=main;bx=x+(e0-bounds[0])/(bounds[1]-bounds[0])*w;by=y+(bounds[3]-n1)/(bounds[3]-bounds[2])*h;bw=(e1-e0)/(bounds[1]-bounds[0])*w;bh=(n1-n0)/(bounds[3]-bounds[2])*h
    d.rectangle((bx,by,bx+bw,by+bh),outline='#71518a',width=3);d.text((bx+10,by+12),'DETAIL AT RIGHT',font=bold(23),fill='#65437e',stroke_width=2,stroke_fill='#fff9ee')
    def scale(rect,bb,pos,length):
        sx,sy=pos;ppk=rect[2]/(bb[1]-bb[0]);end=sx+length*ppk;d.line((sx,sy,end,sy),fill=ink,width=5)
        for val in [0,length/2,length]:
            xx=sx+val*ppk;d.line((xx,sy-9,xx,sy+9),fill=ink,width=3);d.text((xx-12,sy+17),f'{val:g}',font=font(23),fill=ink)
        d.text((end+28,sy+14),'km',font=font(23),fill=ink)
    scale(main,bounds,(150,2810),20);scale(detail,db,(1600,1280),10)
    d.text((640,2810),'Grid origin: approved Falls-course head',font=font(24),fill=muted)
    # Right-side compact ridge table and spacing, clear of the drawing panels.
    rx=1590;ry=1390;d.text((rx,ry),'ORIGINAL RIDGES / CRESTS',font=bold(29),fill=ink)
    d.text((rx,ry+48),'Fall     guide km       front km       drop m',font=bold(25),fill=ink)
    for i,(r,col) in enumerate(zip(design['fronts'],cols)):
        yy=ry+97+i*48;d.line((rx,yy+13,rx+27,yy+13),fill=col,width=5);d.text((rx+42,yy),r['id'][-1],font=bold(25),fill=ink)
        for xx,val in [(rx+142,f"{r['chainage_km']:.2f}"),(rx+345,f"{r['approved_front_length_km']:.1f}"),(rx+556,f"{r['fall_drop_m']:.1f}")]:d.text((xx,yy),val,font=font(25),fill=ink)
    for i,line in enumerate(['Head to 1; 1 to 2; 2 to 3: 12.87 km each.', '3 to 4 and 4 to 5: 1.25 km each.', 'White line: distance guide, not a watercourse.', 'Table lengths precede island interruptions.']):d.text((rx,1770+i*38),line,font=font(24),fill=muted)
    d.text((rx,1960),'ISLAND TERRAIN AND SHORE RULES',font=bold(27),fill=ink)
    for i,line in enumerate(['Gold: beaches meeting local water.', 'Brown: sharper banks and cliffs.', 'Red: over-falls cliffs extending to the bed.', 'Two small interior mountains on BI01.']):d.text((rx,2010+i*39),line,font=font(25),fill=muted)
    # A small context locator without another large terrain allocation.
    lx,ly,lw,lh=1590,2250,560,355
    with np.load(paths['whole_mask'],allow_pickle=False) as f:whole=f['water_feature_id']
    small=Image.fromarray((whole>0).astype(np.uint8)*255).resize((lw,lh),Image.Resampling.NEAREST);del whole
    arr=np.array(small);rgb=np.full((lh,lw,3),(225,222,202),np.uint8);rgb[arr>0]=(151,199,208);im.paste(Image.fromarray(rgb),(lx,ly));d=ImageDraw.Draw(im)
    loc=lambda p:(lx+(p[1]-2100)*lw/2760,ly+(p[0]-1120)*lh/2304)
    saral=load_json(paths['saral']);maincourse=next(f for f in saral['features'] if f['id']=='saral.main');ck=next(k for k in maincourse if k.startswith('course'));d.line([loc(p) for p in maincourse[ck]],fill='#a46740',width=2)
    for name,p in [('Saral',(2380,2400)),('Carrand',(2760,4030)),('Wuran',(1630,3450)),('Osul',(1240,3870))]:d.text(loc(p),name,font=bold(18),fill=ink)
    fx,fy=loc(head);d.ellipse((fx-11,fy-11,fx+11,fy+11),outline='#a5414c',width=3);d.text((fx-85,fy-43),'Falls',font=bold(21),fill='#a5414c')
    d.text((rx,2635),'Mainland: inherited ridge context.',font=font(24),fill=muted)
    d.text((rx,2675),'Final surrounding-land joins are still pending.',font=font(23),fill=muted)
    for rect in [main,detail]:
        x,y,w,h=rect;nx=x+w-52;ny=y+70;d.line((nx,ny+80,nx,ny+10),fill=ink,width=4);d.polygon([(nx,ny),(nx-12,ny+23),(nx+12,ny+23)],fill=ink);d.text((nx-10,ny-37),'N',font=bold(26),fill=ink)
    footer='Coordinates are local east / north kilometres. Spherical distance grid; both map panels have equal horizontal and vertical scales.'
    d.text((40,2880),footer,font=font(23),fill=muted)
    # Clean copy keeps grid, crest lines and common metadata, omitting the
    # guide, index circles, leader lines and inset-box over the main map.
    cd=ImageDraw.Draw(clean);cd.text((1590,1390),'COAST AND TERRAIN COPY',font=bold(31),fill=ink)
    for i,line in enumerate(['Full zone: 5 km grid. Detail: 1 km grid.', 'Coloured lines = approved fall ridges / crests.', 'Ten islands retain their marked sizes and positions.', 'Hydrology remains held for geography review.', 'Mainland shading is inherited context only.']):cd.text((1590,1450+i*43),line,font=font(25),fill=muted)
    clean.paste(im.crop((1590,2250,2440,2730)),(1590,2250));cd=ImageDraw.Draw(clean);cd.text((40,2880),footer,font=font(23),fill=muted)
    # Common scale bars copied from annotated plate, away from drawing areas.
    clean.paste(im.crop((100,2775,1444,2868)),(100,2775));clean.paste(im.crop((1590,1260,2440,1345)),(1590,1260))
    cd=ImageDraw.Draw(clean)
    for rect in [main,detail]:
        x,y,w,h=rect;nx=x+w-52;ny=y+70;cd.line((nx,ny+80,nx,ny+10),fill=ink,width=4);cd.polygon([(nx,ny),(nx-12,ny+23),(nx+12,ny+23)],fill=ink);cd.text((nx-10,ny-37),'N',font=bold(26),fill=ink)
    for i,col in enumerate(cols):
        xx=1590+i*135;cd.line((xx,1760,xx+46,1760),fill=col,width=5);cd.text((xx+61,1743),str(i+1),font=bold(27),fill=ink)
    for draw in [d,cd]:draw.text((1590,2710),'Island design pending review; hydrology held.',font=font(22),fill=muted)
    plate=report.with_name('CARRAND_BREAK_ISLAND_REVIEW_v2.png');blank=report.with_name('CARRAND_BREAK_ISLAND_COASTS_v2.png');im.save(plate);clean.save(blank)
    overview_image=im
    im=Image.new('RGB',(1800,1730),'#f7f5ec');d=ImageDraw.Draw(im)
    d.text((40,25),'BI01 | two-mountain island terrain detail',font=bold(38),fill=ink)
    d.text((40,88),'Mean elevation +100 m above upstream water; gold beaches, brown banks, red over-falls cliffs.',font=font(24),fill=muted)
    dr=(100,240,1450,1200);dvb=[-12,17,-15,9];render_map(dr,dvb);d=ImageDraw.Draw(im);grid(dr,dvb,2,True);lines(dr,dvb);island_lines(dr,dvb,label=False);d=ImageDraw.Draw(im)
    scale(dr,dvb,(110,1500),10)
    d.text((750,1490),'NORTH UP   |   2 km grid',font=bold(25),fill=ink)
    d.text((40,1590),'The eastern projection crosses Fall 1. Its cliff faces extend down to the lower bed.',font=font(26),fill=ink)
    d.text((40,1640),'Other islands: six average +25 m; three larger islands average +80 m, with varied hills and valleys.',font=font(24),fill=muted)
    detail_path=report.with_name('CARRAND_BREAK_ISLAND_BI01_DETAIL_v2.png');im.save(detail_path)
    im=overview_image
    # Numerical projection checks use native geometry, not the raster image.
    points=np.vstack([head,*[np.array(r['native_yx'])[None,:] for r in design['fronts']]])
    en=project(points);back=unproject(en[:,0],en[:,1]).T
    radial=np.hypot(en[:,0],en[:,1]);direct=np.array([inv.length_km([head,p],world,frame) for p in points])
    corners=np.array([[bounds[0],bounds[2]],[bounds[0],bounds[3]],[bounds[1],bounds[2]],[bounds[1],bounds[3]]]);samples=unproject(corners[:,0],corners[:,1]).T
    lengths=[]
    for i in range(4):
        for j in range(i):
            real=inv.length_km([samples[i],samples[j]],world,frame);flat=float(np.linalg.norm(corners[i]-corners[j]));lengths.append(abs(flat/real-1))
    checks=dict(author_bed_approval_exact=approval['bed_design']==cfg['inputs']['design'],projection_roundtrip_native_max_error=float(np.max(abs(back-points)))<1e-7,radial_distance_matches_sphere=float(np.max(abs(radial-direct)))<1e-6,whole_frame_distance_error_below_0_01_percent=max(lengths)<.0001,all_fronts_inside_main=all(np.all((project(a[r['id']+'_segments_native_yx'])[...,0]>=bounds[0])&(project(a[r['id']+'_segments_native_yx'])[...,0]<=bounds[1])&(project(a[r['id']+'_segments_native_yx'])[...,1]>=bounds[2])&(project(a[r['id']+'_segments_native_yx'])[...,1]<=bounds[3])) for r in design['fronts']),source_wet_and_beds_unmodified=file_identity(pp)['sha256']==design['payload']['sha256'],ten_author_islands_rendered=len(island_design['islands'])==10)
    dest=report.with_name('CARRAND_BREAK_ISLAND_REVIEW_v2.json');write_new_json(dest,dict(schema='carrand-break-island-review-v2',inputs=cfg['inputs'],plate=dict(path=plate.relative_to(ROOT).as_posix(),**file_identity(plate)),clean_markup=dict(path=blank.relative_to(ROOT).as_posix(),**file_identity(blank)),largest_island_detail=dict(path=detail_path.relative_to(ROOT).as_posix(),**file_identity(detail_path)),question='Does this ten-island interpretation capture the intended coastlines, terrain and shoreline character? Mean heights use each island\u2019s upstream water level, including islands crossing a fall.',map_panels=drawing_stats,projection=dict(name='spherical azimuthal equidistant',origin_native_yx=head.tolist(),origin_lat_lon_deg=[math.degrees(lat0),math.degrees(lon0)],planet_radius_km=radius,max_native_roundtrip_error=float(np.max(abs(back-points))),max_tested_frame_distance_relative_error=max(lengths)),checks={k:bool(v) for k,v in checks.items()},author_island_geometry_pending=False,new_island_design_approval_pending=True,hydrology_held=True,scope='Island coastline and terrain review; source relief on surrounding mainland remains context only. Mean island heights use individual upstream-water datums. No hydrology computed.',terrain_adopted=False))
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),plate=dict(path=plate.relative_to(ROOT).as_posix(),**file_identity(plate)),clean_markup=dict(path=blank.relative_to(ROOT).as_posix(),**file_identity(blank))))

if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
