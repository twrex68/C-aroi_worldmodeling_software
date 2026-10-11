"""Compare the local head-bank alternatives on equal scales."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
PROFILE=PKG/'profiles/saral_head_land_review_v1.json'
BG='#f8f5eb';INK='#28454a';GREEN='#497553';BLUE='#287990';GRAY='#8c8980'
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if b else 'arial.ttf'),n)

def worker(report):
    p=load_json(PROFILE);r=p['control'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];c=load_json(ROOT/r['path']);assert c['passed'];r=c['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:a={k:f[k] for k in f.files}
    im=Image.new('RGB',(2700,2420),BG);d=ImageDraw.Draw(im)
    def text(x,y,s,n=28,b=False,color=INK):d.text((x,y),s,font=font(n,b),fill=color)
    text(60,32,'MOVED HEADWATER | fitting its banks into the plain',49,True)
    text(60,110,'Your selected 3 km landward shift and 8 km course taper are applied. Water geometry stays fixed below.',28)
    text(60,158,'The earlier high rims need either softer head banks or a wider raised shoulder to meet the surrounding land.',28)
    titles=['GENTLER HEAD BANKS | recommended','BROADER RAISED SHOULDER']
    subtitles=['Lower the head rims to 6 m above water; keep the 4 m terrace.','Keep the earlier rims: about 40-48 m above head water.']
    for col,tag in enumerate(['gentle','wide']):
        x0=60+col*1345;top=350;size=1210;axis=a['axis_km'];extent=6.;z=a[tag+'_solid_m'];wet=a[tag+'_wet'];dep=a[tag+'_depth_m'];dry=~wet;v=np.clip((z-680)/90,0,1);rgb=np.array([216,217,177])*(1-v[...,None])+np.array([150,129,91])*v[...,None];dy,dx=np.gradient(z,(axis[1]-axis[0])*1000);rgb*=np.clip(.91+.30*(-dx+dy)/np.sqrt(1+dx*dx+dy*dy),.5,1.1)[...,None]
        levels=np.floor(z/10);cont=np.zeros(wet.shape,bool);cont[:,1:]|=(levels[:,1:]!=levels[:,:-1])&dry[:,1:]&dry[:,:-1];cont[1:,:]|=(levels[1:,:]!=levels[:-1,:])&dry[1:,:]&dry[:-1,:];rgb[cont]*=.82;v=np.clip(np.nan_to_num(dep)/50,0,1);rgb[wet]=np.array([167,211,216])*(1-v[wet,None])+np.array([45,113,141])*v[wet,None]
        tile=Image.fromarray(np.clip(rgb[::-1],0,255).astype(np.uint8)).resize((size,size),Image.Resampling.BILINEAR);td=ImageDraw.Draw(tile)
        def xy(e,n):return ((e+extent)/(2*extent)*size,(extent-n)/(2*extent)*size)
        td.line([xy(e,n) for e,n in a['section_map_en_km']],fill='#a45447',width=3);td.line([xy(e,n) for e,n in a['head_course_en_km']],fill=BLUE,width=3);cx,cy=xy(0,0);td.ellipse((cx-9,cy-9,cx+9,cy+9),outline='#942e29',width=4);td.text((cx+19,cy+15),'Head: 720 m',font=font(28,True),fill=INK)
        nx=size-45;td.rectangle((nx-25,15,nx+25,123),fill=BG);td.text((nx,30),'N',font=font(25,True),fill=INK,anchor='mm');td.line((nx,105,nx,57),fill=INK,width=3);td.polygon([(nx,48),(nx-8,65),(nx+8,65)],fill=INK);bl=2/(2*extent)*size;td.rectangle((20,size-75,bl+48,size-15),fill=BG);td.line((30,size-29,30+bl,size-29),fill=INK,width=4);td.text((30,size-66),'2 km',font=font(26),fill=INK)
        text(x0,246,titles[col],32,True);text(x0,298,subtitles[col],26);im.paste(tile,(x0,top));d.rectangle((x0,top,x0+size,top+size),outline=INK,width=2)
        text(x0,1582,'Same 12 km square | north up | 10 m elevation bands',25);text(x0,1622,'Land colors share 680-770 m scale; thin blue line locates the narrow gully.',23)
        gx=x0+70;gy=1745;gw=1110;gh=280;ss=a['section_distance_km'];zz=a[tag+'_section_solid_m'];ww=a[tag+'_section_water_m'];rr=a[tag+'_section_regional_m'];lo=640.;hi=780.
        text(x0,1680,'SECTION ALONG RED LINE | elevation above sea datum (m)',26,True)
        def graph(val):return [(gx+(s-ss[0])/(ss[-1]-ss[0])*gw,gy+gh-(v-lo)/(hi-lo)*gh) for s,v in zip(ss,val)]
        for tick in [640,675,710,745,780]:
            yy=gy+gh-(tick-lo)/(hi-lo)*gh;d.line((gx,yy,gx+gw,yy),fill='#dbd5c7');d.text((gx-13,yy),str(tick),font=font(22),fill=INK,anchor='rm')
        d.line(graph(rr),fill=GRAY,width=3);d.line(graph(zz),fill=GREEN,width=4);wp=graph(ww)
        for j in range(len(ss)-1):
            if np.isfinite(ww[j:j+2]).all():d.line(wp[j:j+2],fill=BLUE,width=4)
        d.rectangle((gx,gy,gx+gw,gy+gh),outline=INK,width=2)
        for tick in [-2,0,2,4,6,8]:
            xx=gx+(tick-ss[0])/(ss[-1]-ss[0])*gw;d.text((xx,gy+gh+12),str(tick),font=font(22),fill=INK,anchor='mt')
        text(gx+200,2078,'Kilometres from the head toward the main river; vertical scale enlarged',23)
    text(60,2150,'Both bank adjustments fade back to the earlier treatment over 8 km.',29,True)
    text(60,2200,'Gentle: 1 km outer join. Broad shoulder: 4 km at the head, returning to 1 km.',27)
    text(60,2245,'Green = land/bed; blue = reference water; gray = regional source datum.',25)
    text(60,2290,'Only this local dry-land treatment is undecided. Detailed land texture,',25)
    text(60,2330,'whole-area plain means and hydraulics remain to be completed.',25)
    box=(1930,2150,2630,2370);d.rectangle(box,fill='#e3dac3',outline=INK,width=2);path=a['main_locator_en_km'];mn=path.min(axis=0);mx=path.max(axis=0);scale=min(620/(mx[0]-mn[0]),150/(mx[1]-mn[1]));ox=(box[0]+box[2])/2-(mn[0]+mx[0])/2*scale;oy=(box[1]+box[3])/2+(mn[1]+mx[1])/2*scale;d.line([(ox+e*scale,oy-n*scale) for e,n in path],fill=BLUE,width=4);d.ellipse((ox-8,oy-8,ox+8,oy+8),fill='#942e29');text(box[0]+18,box[1]+10,'Context: head near main-river km 1415',22,True)
    for label,pt in [('Saral',path[0]),('Carrand',path[-1])]:text(ox+pt[0]*scale-30,oy-pt[1]*scale-24,label,19)
    dest=report.parent/'SARAL_HEAD_LAND_REVIEW_v1.png';im.save(dest);out=report.parent/'SARAL_HEAD_LAND_REVIEW_v1.json';rec=dict(control=p['control'],plate=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),question='Fit the moved head with gentler head banks (recommended), or retain the higher rims on a broader raised shoulder?',options=['Gentler head banks','Broader raised shoulder'],scope='Dry-bank treatment on the first 8 km only; accepted B course, water level, width and bed are held. The general bank-union candidate is not yet adopted.',approved=False,terrain_adopted=False)
    write_new_json(out,rec);write_new_json(report,dict(passed=True,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),plate=rec['plate']))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
