"""Render registered bank-join maps and actual terrain cross-sections."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
PROFILE=PKG/'profiles/saral_bank_join_review_v1.json'
BG='#f8f5eb';INK='#28454a';GREEN='#497553';BLUE='#287990';GRAY='#8c8980'

def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if b else 'arial.ttf'),n)

def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    c=load_json(ROOT/p['inputs']['study']['path']);assert c['passed'];r=c['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:a={k:f[k] for k in f.files}
    im=Image.new('RGB',(3200,2200),BG);d=ImageDraw.Draw(im)
    def text(x,y,s,n=29,b=False,color=INK):d.text((x,y),s,font=font(n,b),fill=color)
    text(65,40,'SARAL | joining the canyon banks to the land',54,True)
    text(65,123,'B is applied: head moved 3 km landward; taper over 8 km. All 77 junctions are connected.',32)
    text(65,178,'Review the land transitions below. Accepted courses, water footprints and submerged beds remain fixed.',31)
    names=['MAIN-RIVER JUNCTION','SMALLER TRIBUTARY JUNCTION','MOVED HEAD AND LAND DIVIDE']
    notes=[['Broad canyon sides join around the mouth.','16 km square | Saral tributary 9'],['Smaller terraces merge into the parent valley.','4 km square | Saral tributary 0.0'],['Raised ground separates the head from main water.','12 km square | Saral headwater 11.1.1']]
    locations=[]
    for col,row in enumerate(c['patches']):
        ident=row['id'];x0=65+col*1045;top=350;size=940;axis=a[ident+'_axis_km'];extent=row['half_extent_km'];solid=a[ident+'_solid_m'];land=a[ident+'_land_m'];wet=a[ident+'_wet'];depth=a[ident+'_depth_m'];water=a[ident+'_water_m'];rgb=np.empty((*solid.shape,3),float)
        lo=np.floor(np.nanmin(land)/10)*10;hi=np.ceil(np.nanmax(land)/10)*10;v=np.clip((solid-lo)/max(10,hi-lo),0,1);low=np.array([209,212,168]);high=np.array([149,133,99]);rgb=low*(1-v[...,None])+high*v[...,None]
        dy,dx=np.gradient(solid,(axis[1]-axis[0])*1000);shade=np.clip(.88+.24*(-dx+dy)/np.sqrt(1+dx*dx+dy*dy),.55,1.10);rgb*=shade[...,None]
        band=25 if col==0 else 20 if col==1 else 10;levels=np.floor(land/band);contour=np.zeros(wet.shape,bool);contour[:,1:]|=(levels[:,1:]!=levels[:,:-1])&~wet[:,1:]&~wet[:,:-1];contour[1:,:]|=(levels[1:,:]!=levels[:-1,:])&~wet[1:,:]&~wet[:-1,:];rgb[contour]*=.82
        v=np.clip(np.nan_to_num(depth)/max(10,float(np.nanmax(depth))),0,1);rgb[wet]=np.array([158,207,213])*(1-v[wet,None])+np.array([43,111,137])*v[wet,None];tile=Image.fromarray(np.clip(rgb[::-1],0,255).astype(np.uint8)).resize((size,size),Image.Resampling.BILINEAR);td=ImageDraw.Draw(tile)
        def xy(e,n):return ((e+extent)/(2*extent)*size,(extent-n)/(2*extent)*size)
        section=a[ident+'_section_map_en_km'];line=[xy(e,n) for e,n in section];td.line(line,fill='#9a5445',width=3)
        cx,cy=xy(0,0);td.ellipse((cx-8,cy-8,cx+8,cy+8),outline='#922e29',width=4);td.text((cx+16,cy+8),'Head' if col==2 else 'Mouth',font=font(25,True),fill=INK)
        if col==2:
            # Mark the narrow centreline for visibility, without widening water.
            b=load_json(ROOT/c['inputs']['tributaries']['path']);br=next(q for q in b['branches'] if q['id']==row['branch']);pr=b['payload'];assert file_identity(ROOT/pr['path'])['sha256']==pr['sha256']
            with np.load(ROOT/pr['path'],allow_pickle=False) as f:path=f[br['payload_prefix']+'_native_yx']
            # Registered affine projection is recovered from the pinned main control.
            # Exact outline remains in numeric payload; map stroke is a locator.
            centre=row['native_centre_yx'];lat=np.radians(81.64451043376789-.0122427135785463*centre[0]);east=(path[:,1]-centre[1])*.012308154585798816*np.pi/180*10512.07*np.cos(lat);north=-(path[:,0]-centre[0])*.0122427135785463*np.pi/180*10512.07;td.line([xy(e,n) for e,n in zip(east,north)],fill=BLUE,width=3)
        nx=size-40;td.rectangle((nx-25,15,nx+25,120),fill=BG);td.text((nx,30),'N',font=font(25,True),fill=INK,anchor='mm');td.line((nx,105,nx,57),fill=INK,width=3);td.polygon([(nx,48),(nx-8,65),(nx+8,65)],fill=INK)
        km=2 if col!=1 else 1;bl=km/(2*extent)*size;td.rectangle((20,size-69,40+bl,size-15),fill=BG);td.line((30,size-28,30+bl,size-28),fill=INK,width=4);td.text((30,size-63),str(km)+' km',font=font(24),fill=INK)
        im.paste(tile,(x0,top));d.rectangle((x0,top,x0+size,top+size),outline=INK,width=2)
        text(x0,275,names[col],29,True);text(x0,top+size+17,notes[col][0],26);text(x0,top+size+57,notes[col][1],25)
        text(x0,top+size+97,f'Land shading {lo:.0f}-{hi:.0f} m | bands every {band} m',24)
        gx=x0+65;gy=1530;gw=850;gh=270;ss=a[ident+'_section_distance_km'];zz=a[ident+'_section_solid_m'];ww=a[ident+'_section_water_m'];rr=a[ident+'_section_regional_m'];zlo=np.floor(min(np.min(zz),np.min(rr))/20)*20;zhi=np.ceil(max(np.max(zz),np.max(rr))/20)*20
        def graph(v):return [(gx+(t-ss[0])/(ss[-1]-ss[0])*gw,gy+gh-(h-zlo)/(zhi-zlo)*gh) for t,h in zip(ss,v)]
        text(x0,1450,'SECTION ALONG RED LINE',26,True)
        for tick in np.linspace(zlo,zhi,5):
            yy=gy+gh-(tick-zlo)/(zhi-zlo)*gh;d.line((gx,yy,gx+gw,yy),fill='#dbd5c7',width=1);d.text((gx-12,yy),f'{tick:.0f}',font=font(21),fill=INK,anchor='rm')
        d.line(graph(rr),fill=GRAY,width=3);d.line(graph(zz),fill=GREEN,width=4);wp=graph(ww)
        for i in range(len(ss)-1):
            if np.isfinite(ww[i:i+2]).all():d.line(wp[i:i+2],fill=BLUE,width=4)
        d.rectangle((gx,gy,gx+gw,gy+gh),outline=INK,width=2)
        for tick in np.linspace(ss[0],ss[-1],5):
            xx=gx+(tick-ss[0])/(ss[-1]-ss[0])*gw;d.text((xx,gy+gh+13),f'{tick:.1f}',font=font(21),fill=INK,anchor='mt')
        text(gx+250,gy+gh+47,'Distance along section (km)',23);text(x0,1490,'Elevation above sea datum (m); vertical scale enlarged',23)
    text(65,1920,'PROPOSED OUTER TRANSITIONS',30,True)
    text(65,1972,'Large tributaries: 4 km | smaller branches: 2 km | headwater gullies: 1 km.',29)
    text(65,2020,'Overlapping banks blend continuously; the main river retains its 15 km outer source transition.',28)
    text(65,2070,'Review scope: joined-bank shape and these transition scales. Feature relief, whole-area plain means and hydraulics still need fitting.',27)
    text(65,2120,'Green section = fitted land/bed; blue = reference water; gray = regional source datum. Fine terrain texture is not shown.',26)
    dest=report.parent/'SARAL_BANK_JOIN_REVIEW_v1.png';im.save(dest);out=report.parent/'SARAL_BANK_JOIN_REVIEW_v1.json';rec=dict(inputs=p['inputs'],plate=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),question='Accept the joined-bank shapes and proposed 4/2/1 km tributary outer transitions, including the land divide around the moved head?',options=['Accept joined-bank treatment','Adjust bank transitions'],approved=False,terrain_adopted=False,scope='Dry-land bank fitting only. Selected B headwater, existing courses, water widths and submerged beds remain fixed. Representative source-plain patches; generated upland relief and final means are not represented or released.')
    write_new_json(out,rec);write_new_json(report,dict(passed=True,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),plate=rec['plate']))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
