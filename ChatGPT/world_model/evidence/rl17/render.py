"""One review sheet; same physical scale, raw surface shading, no filled holes.

Reuse ri16 house tint, locator geometry and PIL layout mechanics. Details use
height relative to the eligible panel median, not the invalid valley-floor
estimator. layoutcheck builds the sheet from manufactured fields, saves no image.
"""
import argparse,hashlib,json,math,traceback
from pathlib import Path

p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
CHECK=a.out.parent.name.startswith('layoutcheck')
try:
    import numpy as np
    from scipy import ndimage
    from PIL import Image,ImageDraw,ImageFont
    import cearoi_render_v2 as RD
    import cearoi_s12_sheet_geom_v3 as G
    import l3_plains_stage_v141 as plains
    from world_model import reference_use
    from world_model.tools.qualify_reference_use import read_frame
    req=read(D/'REQUEST.json');frame=req['metric_frame'];h,w=frame['H'],frame['W']
    v=read(D/'verify_r1/out/VERIFY.json');assert v['passed']
    state=read(D/'candidate_r1/out/REPORT.json')
    _,geom=plains.district_latlon_geometry(frame,(h,w))
    dy=float(np.hypot(geom['gyy'][0,0],geom['gxy'][0,0]))*1000.
    dx=np.hypot(geom['gyx'][:,0],geom['gxx'][:,0])*1000.;del geom
    if CHECK:
        yy=np.arange(h,dtype=np.float32)[:,None];xx=np.arange(w,dtype=np.float32)[None,:]
        z22=(310+20*np.sin(xx/40)+12*np.cos(yy/60)).astype(np.float32)
        z23=(z22+5*np.sin(xx/70)).astype(np.float32);mask=np.ones((h,w),bool)
    else:
        def load(folder):
            c=read(folder/'journal/commit-000001.json');path=folder/'journal'/c['blob']['path']
            assert sha(path)==c['blob']['sha256']
            return np.load(path,allow_pickle=False)
        with load(D.parent/'ri16/candidate_r2/out') as f:z22=f['height_m']
        with load(D/'candidate_r1/out') as f:z23=f['height_m'];mask=f['measurement_mask']
        assert sha(D/'candidate_r1/out/REPORT.json')==v['candidate_report_sha256']
    def shading(z,sy,sx,gain=2.):
        gy,gx=np.gradient(z.astype(float));gy*=gain/sy;gx*=gain/np.asarray(sx)
        az=math.radians(315);alt=math.radians(45)
        return np.clip((math.sin(alt)+math.cos(alt)*(gx*math.cos(az)-gy*math.sin(az)))/np.sqrt(1+gx*gx+gy*gy),0,1)
    def house(z):
        rgb=np.empty(z.shape+(3,),np.uint8)
        for lo in range(0,h,256):
            hi=min(h,lo+256);a0=max(0,lo-1);a1=min(h,hi+1);q=z[a0:a1]
            out=RD.hypso_tint(q)*(.35+.65*shading(q,dy,dx[a0:a1,None])[...,None])
            rgb[lo:hi]=np.clip(out[lo-a0:hi-a0],0,255).astype(np.uint8)
        return rgb
    def diverge(z,limit):
        t=np.clip(z/limit,-1,1)[...,None];mid=np.array([246,242,225.]);blue=np.array([50,105,180.]);red=np.array([185,65,45.])
        return np.where(t<0,mid+(-t)*(blue-mid),mid+t*(red-mid)).astype(np.uint8)
    W,H=3840,2630;page=Image.new('RGB',(W,H),'white');draw=ImageDraw.Draw(page);boxes=[];panels=[]
    font=lambda n,b=False:ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf',n)
    title,head,body,small=font(44,True),font(29,True),font(25),font(22)
    def text(x,y,s,f,width,fill='black'):
        lines=[];line=''
        for word in s.split():
            trial=(line+' '+word).strip()
            if draw.textlength(trial,font=f)<=width:line=trial
            else:
                assert line and draw.textlength(word,font=f)<=width,s
                lines.append(line);line=word
        if line:lines.append(line)
        step=f.size+6
        for i,line in enumerate(lines):draw.text((x,y+i*step),line,font=f,fill=fill)
        boxes.append((x,y,width,len(lines)*step));return y+len(lines)*step
    def panel(pic,x,y,pw,ph):
        page.paste(Image.fromarray(pic).resize((pw,ph),Image.Resampling.LANCZOS),(x,y))
        draw.rectangle((x,y,x+pw,y+ph),outline='#333333',width=2);panels.append((x,y,pw,ph))
    def bar(x,y,length,label):
        draw.rectangle((x-10,y-38,x+max(length,90)+12,y+14),fill='white')
        draw.line((x,y,x+length,y),fill='black',width=4);draw.text((x,y-34),label,font=small,fill='black')
    text(50,30,'Attempt 23: level-channel plain on the real inland frame',title,3740)
    text(50,90,'17 November 2026 | Same seed, controls, limits and registered ranges as attempt 22 | No terrain accepted',body,3740)
    text(50,130,'Saved heights independently verified. '+v['status']+' | One released attempt; no retry.',body,3740)
    pw=640;ph=round(pw*h*dy/(w*float(np.mean(dx))));top=250;xs=[50,740,1430]
    crop=v['plain_window'];cy=crop['row']+crop['side']/2;cx=crop['col']+crop['side']/2
    side=305;extent=(side-1)*50.;ry=extent/(2*dy);rx=extent/(2*dx[int(cy)])
    for i,(label,z) in enumerate((('Attempt 22: floors follow',z22),('Attempt 23: level channels',z23),('Change: attempt 23 minus 22',None))):
        text(xs[i],200,label,head,pw)
        pic=house(z) if z is not None else diverge(z23-z22,30.)
        panel(pic,xs[i],top,pw,ph);del pic
        draw.rectangle((xs[i]+(cx-rx)/w*pw,top+(cy-ry)/h*ph,xs[i]+(cx+rx)/w*pw,top+(cy+ry)/h*ph),outline='#d000aa',width=4)
        bar(xs[i]+25,top+ph-25,20000/(w*float(np.mean(dx)))*pw,'20 km')
    lat_s=frame['lat_n']-h*frame['dlat_deg'];lon_e=frame['lon_w']+w*frame['dlon_deg']
    bottom=top+ph+15
    text(50,bottom,'North up. Frame %.3f to %.3f N, %.3f to %.3f E; %.1f by %.1f km. Magenta: shared detail below.'%(lat_s,frame['lat_n'],frame['lon_w'],lon_e,w*np.mean(dx)/1000,h*dy/1000),small,2020)
    text(50,bottom+38,'Overviews: identical absolute-height house tint, raw slopes shaded 2x. Change: blue -30 m, cream 0, red +30 m; clipped at ends.',small,2020)
    # Locator plus compact numerical evidence in the upper-right half.
    lx,lw=2150,530;art=a.root/'Review/Cearoi reference images/Lishan and Palantine V2 flat hill extent.png';Image.MAX_IMAGE_PIXELS=100000000
    with Image.open(art) as im:
        aw,ah=im.size;lh=round(lw*ah/aw);loc=im.convert('RGB').resize((lw,lh),Image.Resampling.LANCZOS)
    text(lx,200,'Lishan and Palantine locator',head,lw);page.paste(loc,(lx,top));panels.append((lx,top,lw,lh))
    geometry=G.sheet_geom('lp');ny,nx=geometry.inverse(np.array([frame['lat_n'],frame['lat_n'],lat_s,lat_s]),np.array([frame['lon_w'],lon_e,lon_e,frame['lon_w']]))
    pts=list(zip(lx+(nx+.5)/aw*lw,top+(ny+.5)/ah*lh));draw.line(pts+[pts[0]],fill='#d000aa',width=5)
    y=text(lx,top+lh+12,'Magenta: inland frame. Fixed 1 km collar; authored heights preserved.',small,lw)
    y=text(lx,y+16,'All 11,864,181 cells reach registered ports by strict descent on the saved surface. Zero interior sinks. All fixed heights and limits pass.',body,lw)
    y=text(lx,y+18,'The high block is still being processed by a plains module. Its results do not establish a suitable high-block form.',body,lw)
    tx,tw=2740,1050;y=200
    y=text(tx,y,'Registered referee: whole measured area',head,tw)
    y=text(tx,y+12,'Measure                         Attempt 22   Attempt 23    Range',body,tw)
    keys=[('Median slope (degrees)','slope_p50_deg'),('90th slope (degrees)','slope_p90_deg'),('1 km relief (m)','relief_1km_mw_m'),('Hurst','structure_hurst')]
    for label,k in keys:
        lo,hi=v['ranges'][k];line='%s:  %.3f  >  %.3f   [%.3f, %.3f]'%(label,v['attempt22_referee'][k],v['referee'][k],lo,hi)
        y=text(tx,y+10,line,body,tw)
    y=text(tx,y+22,'Plain: local hypsometry, complete 1 km windows',head,tw)
    y=text(tx,y+8,'Median normalized height; raw / plane removed. These describe height distribution, with no acceptance threshold.',small,tw)
    old=read(D.parent/'hy17/probe_r1/out/attempt22_plain.json')['series']['1000_0']
    rows=[('Attempt 22',old),('Attempt 23',v['hypsometry']['1000_0'])]+[(k.replace('_',' ').title(),q) for k,q in v['reference_primary_hypsometry'].items()]
    for name,q in rows:
        raw=q['summaries']['raw']['all']['hi_p10_p50_p90'][1];dt=q['summaries']['plane_removed']['all']['hi_p10_p50_p90'][1]
        y=text(tx,y+8,'%s: %.3f / %.3f   (%s windows)'%(name,raw,dt,format(q['complete_windows'],',')),small,tw)
    y=text(tx,y+20,'Hypsometry cannot establish valley spacing or spatial arrangement. The former floor-based shape ranges remain unvalidated.',small,tw)
    assert y<1450 and top+lh<1450
    # Four details at exactly the same 50 m sample spacing and 15.2 km extent.
    def generated_detail(z):
        yp=cy+np.arange(-(side//2),side//2+1)*50/dy;xp=cx+np.arange(-(side//2),side//2+1)*50/dx[int(cy)]
        yy,xx=np.meshgrid(yp,xp,indexing='ij');q=ndimage.map_coordinates(z.astype(float),[yy,xx],order=1,mode='constant',cval=np.nan)
        valid=np.ones(q.shape,bool)
        for yi in (np.floor(yy).astype(int),np.ceil(yy).astype(int)):
            for xi in (np.floor(xx).astype(int),np.ceil(xx).astype(int)):valid&=mask[yi,xi]
        return q,valid
    details=[('Attempt 22: same plain window',*generated_detail(z22)),('Attempt 23: same plain window',*generated_detail(z23))]
    bank=read(D.parent/'hp17/refresh_r1/out/DESCRIPTORS.json');profile=read(a.root/bank['profile']['path']);source_crops={}
    def bound(item):
        q=a.root/item['path'];assert sha(q)==item['sha256'];return q
    for name in ('nebraska_loess','kansas_flint_hills'):
        # The exact configured source spelling is resolved from retained identities.
        if name not in bank['sources']:
            name=next(k for k in v['reference_primary_hypsometry'] if k.startswith(name.split('_')[0]))
        source=bank['sources'][name];fr=source['frames'][0]['frame']
        z,eligible,roles,uncertain,_=read_frame(fr,profile['sources'][name],bound)
        means,masks,_=reference_use._comparison_support(z,eligible,float(fr['transform'][0]),source['consumer_contract'],roles=roles,role_boundary_uncertain=uncertain)
        role='role_'+str(fr['core_role']) if roles is not None else 'landscape_context';ok=masks[role]
        ii=np.pad(ok.cumsum(0).cumsum(1),((1,0),(1,0)));count=ii[side:,side:]-ii[:-side,side:]-ii[side:,:-side]+ii[:-side,:-side]
        r,c=np.unravel_index(int(np.argmax(count)),count.shape)
        q=means[r:r+side,c:c+side];valid=ok[r:r+side,c:c+side]
        if CHECK:q=np.indices((side,side)).sum(0).astype(float);valid=np.ones(q.shape,bool);valid[120:140,120:140]=False
        details.append((name.replace('_',' ').title(),q,valid));source_crops[name]=dict(row=int(r),col=int(c),side=side,eligible_share=float(valid.mean()))
    detail_top=1540;dpw=890;detail_meta=[]
    for i,(label,q,valid) in enumerate(details):
        x=50+i*950;text(x,detail_top-48,label,head,dpw)
        # One-cell stencil exclusion prevents masked values entering displayed shading.
        supported=ndimage.binary_erosion(valid,structure=np.ones((3,3),bool),border_value=0)
        median=float(np.median(q[valid]));rgb=diverge(q-median,40.).astype(float)
        rgb*=.35+.65*shading(q,50.,50.,gain=4.)[...,None];rgb[~supported]=[210,210,210]
        panel(np.clip(rgb,0,255).astype(np.uint8),x,detail_top,dpw,dpw)
        bar(x+25,detail_top+dpw-25,5000/extent*dpw,'5 km')
        text(x,detail_top+dpw+10,'15.2 km square | 50 m samples | median %.1f m'%median,small,dpw)
        detail_meta.append(dict(label=label,median_m=median,display_supported_share=float(supported.mean())))
    text(50,2500,'Details: identical tint relative to each panel median (blue -40 m, cream 0, red +40 m), raw slopes shaded 4x. Grey: unsupported stencil; no gap filling. Earth crops maximize retained support, with first-position tie break.',small,3740)
    text(50,2574,'Does the attempt-23 plain read as the plains you intend?',head,3740)
    for x,y,bw,bh in boxes+panels:assert x>=0 and y>=0 and x+bw<=W and y+bh<=H,(x,y,bw,bh)
    # All normal text boxes and image panels must be disjoint; overlays are intentional and separate.
    for i,b in enumerate(boxes+panels):
        for c in (boxes+panels)[i+1:]:
            assert min(b[0]+b[2],c[0]+c[2])<=max(b[0],c[0]) or min(b[1]+b[3],c[1]+c[3])<=max(b[1],c[1]),(b,c)
    output=dict(passed=True,manufactured_layout_check=CHECK,image_saved=not CHECK,page_size=[W,H],text_boxes=len(boxes),panels=len(panels),source_crops=source_crops,detail=detail_meta,
        candidate_report_sha256=v['candidate_report_sha256'],terrain_generated=False,source_gap_filling=False,relative_median_tint_is_not_valley_floor=True)
    if not CHECK:
        page.save(a.out/'REVIEW.png');output['image_sha256']=sha(a.out/'REVIEW.png')
    (a.out/'RENDER.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
