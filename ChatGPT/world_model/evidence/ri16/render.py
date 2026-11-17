"""ri16: the one review layout of the real inland comparison (R117: locator, scale, lat/lon, legend, the question).

REUSE CHECK: locator art, sheet geometry and house hypsometric tint as il14/render_review.py; the detail tint
(height above a smooth valley-floor surface, 0 to 60 m, shading 4x) and the Earth panel are those of
nf15/variant.py, so the details compare like for like with the fixture plates the author has judged.
A job named layoutcheck_* builds the whole page from manufactured fields and saves NO image: it proves
the layout code before the single counted render.
"""
import argparse,hashlib,json,math,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'))
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
CHECK=a.out.parent.name.startswith('layoutcheck')
try:
    import numpy as np
    from scipy import ndimage
    from PIL import Image,ImageDraw,ImageFont
    import cearoi_render_v2 as RD
    import cearoi_metric_v1 as M
    import cearoi_s12_sheet_geom_v3 as G
    from world_model import reference_use
    request=read(D/'REQUEST.json');frame=request['metric_frame'];h,w=frame['H'],frame['W'];interface=read(a.root/request['profile']['path']);ay,ax=interface['anchor_yx']
    if CHECK:
        rng=np.random.default_rng(1);y,x=np.mgrid[:h,:w]
        base=(310.-.0035*(y+x)/1.4+260.*np.exp(-((y-500)**2+(x-400)**2)/(2*500.**2))).astype(np.float32)
        bump=ndimage.gaussian_filter(rng.standard_normal((h,w)).astype(np.float32),8.);z=(base+20.+25.*bump/np.abs(bump).max()).astype(np.float32)
        edge=np.zeros((h,w),bool);edge[:20]=edge[-20:]=True;edge[:,:20]=edge[:,-20:]=True;z[edge]=base[edge];mask=ndimage.binary_erosion(~edge,iterations=20)
        ports=np.zeros((h,w),bool);ports[-1]=True;major=np.zeros((h,w),bool);major[::400]=True;sinks=np.zeros((h,w),bool)
        verify=dict(passed=True,checks=dict(fixed_exact=True,complete_drainage=True,within_saved_limits=True,interior_sinks=0,cells_not_reaching_a_port=0),referee=dict(slope_p50_deg=1.6,slope_p90_deg=3.2,relief_1km_mw_m=21.,structure_hurst=.54),
            referee_passed=True,failed_ranges=[],ranges=None,raise_limit_m=60.26,regions=dict(measured=dict(mean_above_coarse_m=20.,on_coarse_surface_share=.1,on_raise_limit_share=.04,share_of_measured=1.),
            plain_below_340m=dict(mean_above_coarse_m=22.,on_coarse_surface_share=.05,on_raise_limit_share=.04,share_of_measured=.85),high_block_340m_and_above=dict(mean_above_coarse_m=9.,on_coarse_surface_share=.5,on_raise_limit_share=.03,share_of_measured=.15)),
            plain_like_for_like=dict(slope_p50_deg=1.6,slope_p90_deg=3.2,relief_1km_median_m=21.,height_above_floor_p50_m=17.,height_above_floor_p95_m=33.,valley_floor_share=.03,distance_to_valley_floor_p90_m=3500.),
            steps=dict(plain_below_340m={'0':dict(over_5m_share=.004,max_m=18.)}))
        status='LAYOUT CHECK, MANUFACTURED FIELDS';blob_sha='0'*64
    else:
        C=D/'candidate_r2/out';state=read(C/'REPORT.json');entry=read(C/'journal/commit-000001.json');blob=C/'journal'/entry['blob']['path'];blob_sha=sha(blob)
        assert blob_sha==entry['blob']['sha256'] and state['scientific_acceptance'] is False
        verify=read(D/'verify_r3/out/VERIFY.json');assert verify['candidate_blob_sha256']==blob_sha
        with np.load(blob,allow_pickle=False) as f:z,base,mask,ports=(f[k] for k in ('height_m','baseline_m','measurement_mask','outlets'))
        dp=D/'verify_r3/out/DRAINAGE.npz';assert sha(dp)==verify['drainage_sha256']
        with np.load(dp,allow_pickle=False) as f:major,sinks=f['major_channels'],f['sinks']
        status=state['status']
    assert z.shape==(h,w)==base.shape
    meanlat=frame['lat_n']-.5*h*frame['dlat_deg'];dy=frame['dlat_deg']*M.KM_PER_DEG*1000;dx=frame['dlon_deg']*M.KM_PER_DEG*1000*math.cos(math.radians(meanlat))
    def shade_of(values,gain):
        gy,gx=np.gradient(values.astype(float));gy*=gain/dy;gx*=gain/dx;az=math.radians(315.);alt=math.radians(45.)
        return np.clip((math.sin(alt)+math.cos(alt)*(gx*math.cos(az)-gy*math.sin(az)))/np.sqrt(1+gx*gx+gy*gy),0,1)
    def house(field):                                                       # house hypsometric tint, shading 2x, in row chunks
        pic=np.empty(field.shape+(3,),np.uint8)
        for s in range(0,field.shape[0],256):
            e=min(field.shape[0],s+256);lo=max(0,s-1);hi=min(field.shape[0],e+1);v=field[lo:hi].astype(float)
            rgb=np.clip(RD.hypso_tint(v)*(.35+.65*shade_of(v,2.)[...,None]),0,255).astype(np.uint8);pic[s:e]=rgb[s-lo:e-lo]
        return pic
    lo_c,mid_c,hi_c=np.array([70,120,80.]),np.array([215,200,140.]),np.array([150,95,60.])
    def ramp(v):
        v=np.clip(v,0,1)[...,None];return np.where(v<.5,lo_c+(mid_c-lo_c)*(v/.5),mid_c+(hi_c-mid_c)*((v-.5)/.5))
    def above_floor(q,cell=50.):
        k=int(round(3000./cell));floor=ndimage.gaussian_filter(ndimage.minimum_filter(q,size=k,mode='nearest'),k/2.,mode='nearest');return q-np.minimum(floor,q)
    TOP=60.
    def detail(q):                                                          # the fixture-plate tint: height above valley floors, shading 4x
        r=above_floor(q.astype(float));return (ramp(r/TOP)*(.35+.65*shade_of(r,4.)[...,None])).astype(np.uint8)
    font=lambda size,bold=False:ImageFont.truetype('arialbd.ttf' if bold else 'arial.ttf',size)
    W,H=4700,3560;page=Image.new('RGB',(W,H),'white');draw=ImageDraw.Draw(page);boxes=[];panels=[]
    def text(x,y,s,f,width,fill=(20,20,20),gap=6):
        words=s.split(' ');lines=[];line=''
        for word in words:
            trial=(line+' '+word).strip()
            if draw.textlength(trial,font=f)<=width or not line:line=trial
            else:lines.append(line);line=word
        lines.append(line);step=f.size+gap
        for i,l in enumerate(lines):draw.text((x,y+i*step),l,font=f,fill=fill)
        boxes.append([x,y,width,len(lines)*step]);assert all(draw.textlength(l,font=f)<=width+2 for l in lines),s
        return y+len(lines)*step
    big,head,body,small=font(46,True),font(30,True),font(25),font(22)
    margin=60;y0=text(margin,40,'Lishan / Palantine inland frame: first real comparison of the network-first plains form (floors follow the coarse surface)',big,W-2*margin)
    y0=text(margin,y0+6,'Round ri16, 16 November 2026. One attempt, one layout. Engineering comparison on coarse registered controls. NOT accepted terrain. Status: '+status,body,W-2*margin)
    # Row 1: three whole-frame overviews.
    pw=880;ph=int(round(pw*h*dy/(w*dx)));top=y0+70;cols=[margin+i*(pw+50) for i in range(3)]
    dzf=z.astype(float)-base
    over=[('1. Coarse surface before (registered control)',house(base)),('2. Generated heights',house(z)),
        ('3. Height added above the coarse surface',(ramp(dzf/verify['raise_limit_m'])*(.35+.65*shade_of(dzf,4.)[...,None])).astype(np.uint8))]
    side=640;km=side*dy/1000.
    def clampbox(cy,cx):return int(np.clip(cy-side//2,0,h-side)),int(np.clip(cx-side//2,0,w-side))
    away=ndimage.distance_transform_edt(mask)
    plain=mask&(base<340.);by,bx=np.unravel_index(int(np.argmax(np.where(plain,away,0))),away.shape)
    contour=mask&(np.abs(base.astype(float)-340.)<1.);cy,cx=np.unravel_index(int(np.argmax(np.where(contour,away,0))),away.shape) if contour.any() else (h//4,w//4)
    crops=[('A',)+clampbox(ay,ax)+((220,0,170),'around the registered anchor'),('B',)+clampbox(by,bx)+((0,90,170),'plain, farthest from the fixed collar'),
        ('C',)+clampbox(cy,cx)+((200,90,0),'edge of the high block (coarse surface 340 m)')]
    for (label,pic),x in zip(over,cols):
        text(x,top-44,label,head,pw);page.paste(Image.fromarray(pic).resize((pw,ph),Image.Resampling.LANCZOS),(x,top));panels.append([x,top,pw,ph]);draw.rectangle((x,top,x+pw,top+ph),outline='black',width=2)
        for name,r0,c0,colour,_ in crops:
            rect=(x+c0/w*pw,top+r0/h*ph,x+(c0+side)/w*pw,top+(r0+side)/h*ph);draw.rectangle(rect,outline=colour,width=4);draw.text((rect[0]+6,rect[1]+4),name,font=head,fill=colour)
        length=50000./(w*dx)*pw;draw.rectangle((x+16,top+ph-70,x+44+length,top+ph-14),fill='white');draw.line((x+30,top+ph-28,x+30+length,top+ph-28),fill='black',width=4);draw.text((x+30,top+ph-62),'50 km',font=small,fill='black')
    lat_s=frame['lat_n']-h*frame['dlat_deg'];lon_e=frame['lon_w']+w*frame['dlon_deg']
    text(cols[0],top+ph+8,'Frame %.3f N to %.3f N, %.3f E to %.3f E; north up; %d by %d cells of %.1f by %.1f m (%.0f by %.0f km).'%(lat_s,frame['lat_n'],frame['lon_w'],lon_e,w,h,dx,dy,w*dx/1000,h*dy/1000),small,3*pw+100)
    yb=text(cols[0],top+ph+40,'Panels 1 and 2: house hypsometric tint on absolute height, shading 2x. Panel 3: green 0 m to brown %.0f m (the raise limit), shading 4x. The outer 1 km is a fixed collar at the coarse height.'%verify['raise_limit_m'],small,3*pw+100)
    # Right column: locator and drainage.
    lx=cols[2]+pw+70;lw=640;art=a.root/'Review/Cearoi reference images/Lishan and Palantine V2 flat hill extent.png';Image.MAX_IMAGE_PIXELS=100000000
    with Image.open(art) as image:
        aw,ah=image.size;lh=int(round(lw*ah/aw));locator=image.convert('RGB').resize((lw,lh),Image.Resampling.LANCZOS)
    text(lx,top-44,'Locator: Lishan and Palantine sheet',head,lw);page.paste(locator,(lx,top));panels.append([lx,top,lw,lh]);draw.rectangle((lx,top,lx+lw,top+lh),outline='black',width=2)
    geom=G.sheet_geom('lp');la=np.array([frame['lat_n'],frame['lat_n'],lat_s,lat_s]);lo=np.array([frame['lon_w'],lon_e,lon_e,frame['lon_w']])
    ny,nx=geom.inverse(la,lo);pts=list(zip(lx+(nx+.5)/aw*lw,top+(ny+.5)/ah*lh));draw.line(pts+[pts[0]],fill=(220,0,170),width=5)
    text(lx,top+lh+8,'Magenta: the inland test frame.',small,lw)
    gx0=lx+lw+60;dw=min(W-margin-gx0,560);dh=int(round(dw*h*dy/(w*dx)));dtop=top;text(gx0,dtop-44,'Drainage on the saved heights',head,dw)
    drain=np.full((dh,dw,3),246,np.uint8)
    def mark(m,colour,grow):
        small_m=np.asarray(Image.fromarray((ndimage.binary_dilation(m,iterations=grow)*255).astype(np.uint8)).resize((dw,dh),Image.Resampling.BOX))>0;drain[small_m]=colour
    mark(major,(30,90,180),3);mark(ports,(0,150,160),4);mark(sinks,(210,35,25),8)
    page.paste(Image.fromarray(drain),(gx0,dtop));panels.append([gx0,dtop,dw,dh]);draw.rectangle((gx0,dtop,gx0+dw,dtop+dh),outline='black',width=2)
    text(gx0,dtop+dh+8,'Blue: channels draining 25 km2 or more. Teal: registered ports on the frame edge. Red: cells with no lower neighbour (%d).'%verify['checks']['interior_sinks'],small,dw)
    # Row 2: native details and one Earth example by the same tint.
    dtop2=max(yb,top+ph+110)+70;dcols=[margin+i*(side+45) for i in range(4)]
    for (name,r0,c0,colour,what),x in zip(crops,dcols):
        text(x,dtop2-44,'%s. Native 1:1, %s'%(name,what),small,side);page.paste(Image.fromarray(detail(z[r0:r0+side,c0:c0+side])),(x,dtop2));panels.append([x,dtop2,side,side]);draw.rectangle((x,dtop2,x+side,dtop2+side),outline=colour,width=4)
        length=5000./dx;draw.rectangle((x+12,dtop2+side-60,x+36+length,dtop2+side-10),fill='white');draw.line((x+24,dtop2+side-22,x+24+length,dtop2+side-22),fill='black',width=4);draw.text((x+24,dtop2+side-54),'5 km',font=small,fill='black')
        text(x,dtop2+side+6,'Centre %.3f N, %.3f E; %.0f km a side.'%(frame['lat_n']-(r0+side/2)*frame['dlat_deg'],frame['lon_w']+(c0+side/2)*frame['dlon_deg'],km),small,side)
    bank=read(E/'LP_R04_20261025/dqi12/measure_r1/out/DESCRIPTORS.json');source=bank['sources']['nebraska_loess'];fr=source['frames'][0]['frame']
    hp,mp=a.root/fr['source']['path'],a.root/fr['mask']['path'];assert sha(hp)==fr['source']['sha256'] and sha(mp)==fr['mask']['sha256']
    with np.load(hp,allow_pickle=False) as f:ze=f[fr['height_key']]
    with np.load(mp,allow_pickle=False) as f:eligible=f[fr['mask_key']].astype(bool)
    means,masks,_=reference_use._comparison_support(ze,eligible,float(abs(fr['transform'][0])),source['consumer_contract'],target_spacing_m=50);full=masks['landscape_context']
    eh,ew=min(side,full.shape[0]),min(side,full.shape[1]);ii=np.pad(np.cumsum(np.cumsum(full,0),1),((1,0),(1,0)));count=ii[eh:,ew:]-ii[:-eh,ew:]-ii[eh:,:-ew]+ii[:-eh,:-ew]
    r0,c0=np.unravel_index(int(np.argmax(count)),count.shape);crop=means[r0:r0+eh,c0:c0+ew].copy();ok=full[r0:r0+eh,c0:c0+ew]
    if not ok.all():
        _,(iy,ix)=ndimage.distance_transform_edt(~ok,return_indices=True);crop=crop[iy,ix]
    pic=detail(crop);pic[~ok]=(150,150,150);x=dcols[3];text(x,dtop2-44,'Earth, same tint and scale: Nebraska loess plain',small,side)
    page.paste(Image.fromarray(pic),(x,dtop2));panels.append([x,dtop2,ew,eh]);draw.rectangle((x,dtop2,x+ew,dtop2+eh),outline='black',width=3)
    text(x,dtop2+side+6,'Qualified reference, 50 m cells, %d by %d cells. Grey: held source cells. Shown for comparison only; no Earth heights enter the generator.'%(ew,eh),small,side)
    yl=text(margin,dtop2+side+130,'Details A, B, C and the Earth panel: tint is height above a smooth valley-floor surface, green 0 m to brown 60 m, shading 4x, 50 m cells at 1:1. This is the tint of the fixture plates.',small,4*side+135)
    # Text column: numbers and the question.
    tx=dcols[3]+side+70;tw=W-margin-tx;ty=dtop2-44;c=verify['checks'];m=verify['referee'];reg=verify['regions'];lf=verify['plain_like_for_like']
    ty=text(tx,ty,'Checks on the saved heights (independent readback)',head,tw)
    ty=text(tx,ty+4,'Fixed cells and anchor exact: %s. Every cell drains to a port: %s (%d cells without a lower neighbour, %d not reaching a port). Inside the raise and lower limits: %s.'%('yes' if c['fixed_exact'] else 'NO','yes' if c['complete_drainage'] else 'NO',c['interior_sinks'],c['cells_not_reaching_a_port'],'yes' if c['within_saved_limits'] else 'NO'),body,tw)
    ty=text(tx,ty+18,'Project referee, whole measured area',head,tw)
    ty=text(tx,ty+4,'Median slope %.2f deg, 90th percentile %.2f deg, 1 km relief %.1f m, Hurst %.2f. %s'%(m['slope_p50_deg'],m['slope_p90_deg'],m['relief_1km_mw_m'],m['structure_hurst'],
        'All four inside the registered ranges.' if verify['referee_passed'] else 'OUTSIDE the registered range: '+', '.join(verify['failed_ranges'])+'.'),body,tw)
    ty=text(tx,ty+18,'Where the height went',head,tw)
    for key,label in (('plain_below_340m','Plain (coarse surface below 340 m)'),('high_block_340m_and_above','High block (340 m and above)')):
        if key in reg:
            r=reg[key];ty=text(tx,ty+4,'%s, %.0f%% of measured ground: mean %.1f m above the coarse surface; %.0f%% left on the coarse surface; %.1f%% on the raise limit.'%(label,100*r['share_of_measured'],r['mean_above_coarse_m'],100*r['on_coarse_surface_share'],100*r['on_raise_limit_share']),body,tw)
    ty=text(tx,ty+18,'Plain, like for like with real plains (one 51 km square)',head,tw)
    ty=text(tx,ty+4,'Valley-floor share %.1f%% (real 0.5 to 7.9). Median height above valley floors %.1f m (real 14.7 to 31.9). Distance to a valley floor, 90th percentile, %.1f km (real 3.1 to 6.9). Neighbouring cells more than 5 m apart: %.2f%%.'%(
        100*lf['valley_floor_share'],lf['height_above_floor_p50_m'],lf['distance_to_valley_floor_p90_m']/1000.,100*verify['steps']['plain_below_340m']['0']['over_5m_share']),body,tw)
    ty=text(tx,ty+18,'Known before the run',head,tw)
    ty=text(tx,ty+4,'The plains form is not the right module for the high block; expect it to look wrong there. The frame edge is a fixed 1 km collar. The coarse surface carries no valleys, so every valley here is generated. Only one authored point exists in the frame.',body,tw)
    ty=text(tx,ty+18,'Question for the author',head,tw,fill=(150,20,20))
    ty=text(tx,ty+4,'On the plain (details A and B), does this read as the plains you intend at real scale, as it did on the fixture? What looks wrong in panels 2 and 3 that the next step must fix first?',body,tw,fill=(150,20,20))
    assert max(ty,yl)<=H-30 and dtop2+side<H,('page overflow',ty,yl,dtop2+side)
    for i,(x1,y1,w1,h1) in enumerate(boxes):assert x1>=0 and x1+w1<=W+2 and y1+h1<=H,('text outside page',i)
    hit=lambda p,q:p[0]<q[0]+q[2] and q[0]<p[0]+p[2] and p[1]<q[1]+q[3] and q[1]<p[1]+p[3]
    for i,b in enumerate(boxes):
        for j,q in enumerate(panels):assert not hit(b,q),('text over panel',i,j,b,q)
        for j,q in enumerate(boxes[:i]):assert not hit(b,q),('text over text',i,j,b,q)
    for i,b in enumerate(panels):
        for j,q in enumerate(panels[:i]):assert not hit(b,q),('panel over panel',i,j,b,q)
    info=dict(page=[W,H],overview=[pw,ph],crops=[dict(name=n,row=r,col=c,what=wh) for n,r,c,_,wh in crops],earth_crop=[int(eh),int(ew)],text_boxes=len(boxes),panels=panels,candidate_blob_sha256=blob_sha,layout_check=CHECK,image_saved=not CHECK)
    if CHECK:(a.out/'LAYOUT.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')
    else:
        page.save(a.out/'REVIEW.png',optimize=True);info['image_sha256']=sha(a.out/'REVIEW.png');(a.out/'RENDER.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
