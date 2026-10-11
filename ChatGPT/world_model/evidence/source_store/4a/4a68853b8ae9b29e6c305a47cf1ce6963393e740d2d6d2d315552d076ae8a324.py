"""Three equal-scale maps for the local headwater routing decision."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_width_revision_reader_v1 as mr
import saral_confluence_reader_v2 as cr
import saral_bank_preview_v2 as banks
import saral_continuous_terrain_v2 as original
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_headwater_review_v3.json'
BG='#f8f5eb';INK='#28454a';RED='#ad514b';GREEN='#337c63';BLUE='#4a9eb0';LAND='#e3dac3'


def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if b else 'arial.ttf'),n)


def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    c=load_json(ROOT/p['inputs']['options']['path']);assert all(c['checks'].values())
    for key in ['option_A_check','option_B_check']:assert load_json(ROOT/p['inputs'][key]['path'])['passed']
    main=mr.SaralWidthRevision(ROOT/c['inputs']['main']['path']);r=c['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:vals={k:f[k] for k in f.files}
    data={tag:{k[len(tag)+1:]:v for k,v in vals.items() if k.startswith(tag+'_') and not k.startswith('original_main_') and not k.startswith('original_branch_') and not k.startswith('original_clearance_')} for tag in ['original','A','B']}
    origin=main.xyz(*data['original']['native_yx'][0]);lon=np.arctan2(origin[1],origin[0]);east=np.array([-np.sin(lon),np.cos(lon),0.]);north=np.cross(origin,east)
    def project(pts):
        dot=np.clip(pts@origin,-1,1);angle=np.arctan2(np.linalg.norm(np.cross(pts,origin),axis=-1),dot);factor=np.divide(angle,np.sin(angle),out=np.ones_like(angle),where=angle>1e-12)*main.radius
        return np.c_[(pts@east)*factor,(pts@north)*factor]
    lo,hi=p['extent_km'][:2];axis=np.arange(lo,hi+p['grid_step_km']/2,p['grid_step_km']);xx,yy=np.meshgrid(axis,axis);rho=np.hypot(xx,yy);direction=np.divide(xx[...,None]*east+yy[...,None]*north,rho[...,None],out=np.zeros((*rho.shape,3)),where=rho[...,None]>0);pts=(np.cos(rho/main.radius)[...,None]*origin+np.sin(rho/main.radius)[...,None]*direction).reshape(-1,3);wet=[];dep=[]
    for st in range(0,len(pts),8192):
        out=main.sample_xyz(pts[st:st+8192]);wet.append(out['kind']==1);dep.append(out['water_m']-out['bed_m'])
    wet=np.concatenate(wet).reshape(xx.shape);dep=np.concatenate(dep).reshape(xx.shape);value=np.clip(np.nan_to_num(dep)/60,0,1);rgb=np.empty((*xx.shape,3),np.uint8);rgb[:]=[227,218,195];light=np.array([173,214,219]);dark=np.array([54,120,146]);rgb[wet]=(light[None,:]*(1-value[wet,None])+dark[None,:]*value[wet,None]).astype(np.uint8)
    models={tag:cr.SaralBranchTerrain(a,main) for tag,a in data.items()}
    paths={}
    for tag,m in models.items():
        s=m.data['chainage_km'];dist=np.linspace(0,s[-1],1001);i=np.clip(np.searchsorted(s,dist,side='right')-1,0,len(s)-2);f=(dist-s[i])/(s[i+1]-s[i]);ang=f*m.theta[i];pts=np.cos(ang)[:,None]*m.a[i]+np.sin(ang)[:,None]*m.tangent[i];paths[tag]=project(pts)
    im=Image.new('RGB',(2800,2020),BG);d=ImageDraw.Draw(im)
    def text(x,y,s,n=27,b=False,color=INK):d.text((x,y),s,font=font(n,b),fill=color)
    text(60,35,'SARAL HEADWATER | one local routing correction',49,True)
    text(60,110,'The widened main river reaches the head of a small gully that should drain through a different tributary.',29)
    text(60,167,f"Original head: {c['original']['head_water_m']:.1f} m water | main river here: {c['original']['main_water_at_head_m']:.1f} m | difference: {c['original']['head_water_level_difference_m']:.1f} m",30,True)
    text(60,228,'The eleven joined-bed forms you accepted stay fixed. Both options preserve the main river and the existing parent mouth of this gully.',26)
    headings=['CURRENT | unintended overlap','A | SHORTEN THE HEADWATER','B | MOVE THE HEAD LANDWARD']
    captions=[['About 1.25 km begins inside the main river.','The surface mismatch makes this an unintended link.'],['Remove the first 4.45 km; retain the rest exactly.','26.08 km remains; sampled water gap 2.02 km.'],['Shift the head 3 km; taper back over 8 km.','29.94 km remains; sampled water gap 2.37 km.']]
    for col,tag in enumerate(['original','A','B']):
        x=60+col*915;top=375;size=820;xx0=x+25;text(x,312,headings[col],28,True)
        tile=Image.fromarray(rgb[::-1]).resize((size,size),Image.Resampling.BILINEAR);td=ImageDraw.Draw(tile)
        def mp(path):return [(float((a-lo)/(hi-lo)*size),float((hi-b)/(hi-lo)*size)) for a,b in path]
        # Original route remains a thin ghost in each alternative. Its drawn
        # stroke is deliberately thicker than the 22-70 m physical water width.
        old=mp(paths['original'])
        for j in range(0,len(old)-1,12):td.line(old[j:j+7],fill=RED,width=3)
        route=mp(paths[tag]);color=RED if tag=='original' else GREEN;td.line(route,fill=color,width=5)
        hx,hy=route[0];td.ellipse((hx-10,hy-10,hx+10,hy+10),fill=BG,outline=color,width=4)
        td.text((hx+18,hy+20 if tag=='B' else hy-18),'Head',font=font(25,True),fill=color)
        if tag=='B':
            ox,oy=old[0];td.line((ox,oy,hx,hy),fill=INK,width=3);td.text(((ox+hx)/2,(oy+hy)/2-32),'3 km',font=font(24,True),fill=INK,anchor='mm')
        if tag=='original':
            td.ellipse((old[0][0]-29,old[0][1]-29,old[0][0]+29,old[0][1]+29),outline=RED,width=4)
        nx=size-40;ny=40;td.rectangle((nx-22,ny-24,nx+22,ny+77),fill=BG);td.text((nx,ny-10),'N',font=font(23,True),fill=INK,anchor='mm');td.line((nx,ny+58,nx,ny+12),fill=INK,width=3);td.polygon([(nx,ny+6),(nx-8,ny+23),(nx+8,ny+23)],fill=INK)
        bx=28;by=size-33;bl=5/(hi-lo)*size;td.rectangle((bx-8,by-37,bx+bl+12,by+10),fill=BG);td.line((bx,by,bx+bl,by),fill=INK,width=4);td.text((bx,by-31),'5 km',font=font(23),fill=INK)
        im.paste(tile,(xx0,top));d.rectangle((xx0,top,xx0+size,top+size),outline=INK,width=2)
        for v in [-10,-5,0,5,10]:
            pos=xx0+(v-lo)/(hi-lo)*size;d.text((pos,top+size+12),str(v),font=font(21),fill=INK,anchor='mt')
        text(x+93,1246,'East / north kilometres from the old head',23)
        for j,line in enumerate(captions[col]):text(x,1310+j*43,line,25,j==0)
    text(60,1451,'WHAT STAYS FIXED',27,True)
    for k,line in enumerate(['Main river widths, broad depths and accepted junction beds.','The other 76 tributary courses and every existing parent mouth.','The retained portion of this gully: water levels, depth and width controls.']):text(60,1500+44*k,line,26)
    text(60,1657,'CHECKED BEFORE REVIEW',27,True)
    text(60,1705,'Both alternatives retain all 77 intended parent contacts and pass the full-tree unintended-contact screen.',26)
    text(60,1749,'Neither sampled footprint intersects a mapped generated feature; both lie on source-plain cells.',26)
    text(60,1793,'The 2 km separation is a proposed layout margin. The intervening land divide still needs terrain fitting.',26)
    # Whole-course locator provides context without implying a second detailed map scale.
    loc=(1860,1465,2710,1765);d.rectangle(loc,fill=LAND,outline=INK,width=2);route=project(main.xyz(*main.data['native_yx'].T));mn=route.min(axis=0);mx=route.max(axis=0);scale=min((loc[2]-loc[0]-80)/(mx[0]-mn[0]),(loc[3]-loc[1]-65)/(mx[1]-mn[1]));ox=(loc[0]+loc[2])/2-(mn[0]+mx[0])/2*scale;oy=(loc[1]+loc[3])/2+(mn[1]+mx[1])/2*scale
    rr=[(ox+a*scale,oy-b*scale) for a,b in route];d.line(rr,fill=BLUE,width=5);x,y=rr[0];text(x-20,y-25,'Saral',22,True);x,y=rr[-1];text(x-75,y-34,'Carrand',22,True);d.ellipse((ox-10,oy-10,ox+10,oy+10),fill=RED);text(1910,1484,'Whole-course locator | around river km 1415',22,True)
    text(60,1870,'Red = original course; green = proposed course. Route strokes are enlarged for visibility; physical gully width is 22-70 m.',25)
    text(60,1930,'DECISION: A shortens this headwater; B preserves more length by moving its head. Main-river geometry is unchanged in both.',27,True)
    dest=report.parent/'SARAL_HEADWATER_REVIEW_v3.png';im.save(dest);out=report.parent/'SARAL_HEADWATER_REVIEW_v3.json'
    rec=dict(inputs=p['inputs'],plate=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),projection='Spherical azimuthal equidistant, north up; all three detail maps 20 x 20 km, centred on original head.',question='Resolve the unintended main/headwater overlap by A shortening the headwater by 4.45 km, or B shifting its head 3 km landward with an 8 km taper?',options=['A: shorten the headwater','B: shift the head landward'],scope='Only the head reach of saral.11.1.1. Accepted main and junction-bed forms remain fixed. Headwater and source-land candidate not adopted before selection.',approved=False,terrain_adopted=False,hydrology_computed=False)
    write_new_json(out,rec);write_new_json(report,dict(passed=True,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),plate=rec['plate']))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [mr,cr,banks,original,inv]]))
