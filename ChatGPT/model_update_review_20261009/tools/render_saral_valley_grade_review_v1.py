"""Render source-relief and proposed mountain-margin cuts at matched scales."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run

PROFILE = PKG/'profiles/saral_valley_grade_review_v1.json'
BG = '#f8f5eb'
INK = '#28454a'
BLUE = '#287990'
GREEN = '#40764b'
RED = '#a24936'

def font(n, bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if bold else 'arial.ttf'), n)

def worker(report):
    p = load_json(PROFILE)
    r = p['inputs']['study']
    assert file_identity(ROOT/r['path'])['sha256'] == r['sha256']
    c = load_json(ROOT/r['path'])
    assert c['passed']
    r = c['payload']
    assert file_identity(ROOT/r['path'])['sha256'] == r['sha256']
    with np.load(ROOT/r['path'], allow_pickle=False) as f:
        a = {k:f[k] for k in f.files}
    im = Image.new('RGB', (3300, 3240), BG)
    d = ImageDraw.Draw(im)
    def text(x,y,s,n=29,b=False,color=INK):
        d.text((x,y),s,font=font(n,b),fill=color)
    text(65,40,'SARAL | connecting mountain slopes to the river valleys',52,True)
    text(65,115,'Accepted canyon cuts above; proposed surrounding hillslope grading below. Each map is 80 km square; north is up.',32)
    text(65,167,'The channels and inner canyon banks stay fixed. Broader slopes and dry drainage valleys now approach them from the hills.',29)
    text(65,215,'Regional landform preview from inherited source relief. Fine mountain detail and hydrology remain to follow.',27,color='#7b6444')
    size = 920
    for col,row in enumerate(c['patches']):
        ident = row['id']; x0 = 65+col*1070; extent = row['half_extent_km']
        axis = a[ident+'_axis_km']; wet = a[ident+'_wet']; lowering = a[ident+'_additional_lowering_m']
        source = a[ident+'_cut_m']; fitted = a[ident+'_graded_m']; depth = a[ident+'_depth_m']
        lo = np.floor(row['dry_height_min_max_m'][0]/50)*50
        hi = np.ceil(row['dry_height_min_max_m'][1]/50)*50
        text(x0,286,chr(65+col)+'  '+row['family']+' tributary group',33,True)
        for j,(z,title) in enumerate([(source,'ACCEPTED CANYON CUTS'),(fitted,'PROPOSED SURROUNDING VALLEY GRADING')]):
            top = 380+j*1040
            text(x0,top-50,title,26,True)
            v = np.clip((z-lo)/(hi-lo),0,1)
            rgb = np.array([217,216,170])*(1-v[...,None])+np.array([133,121,91])*v[...,None]
            # Use dry-source terrain gradients; water colour has its own depth scale.
            dy,dx = np.gradient(np.where(wet,source,z),(axis[1]-axis[0])*1000)
            shade = np.clip(.92+.45*(-dx+dy)/np.sqrt(1+dx*dx+dy*dy),.60,1.13)
            rgb *= shade[...,None]
            levels = np.floor(z/50); contour = np.zeros(wet.shape,bool)
            contour[:,1:] |= (levels[:,1:]!=levels[:,:-1])&~wet[:,1:]&~wet[:,:-1]
            contour[1:,:] |= (levels[1:,:]!=levels[:-1,:])&~wet[1:,:]&~wet[:-1,:]
            rgb[contour] *= .75
            dep = np.clip(np.nan_to_num(depth)/max(10,float(np.nanmax(depth))),0,1)
            rgb[wet] = np.array([146,207,217])*(1-dep[wet,None])+np.array([38,101,134])*dep[wet,None]
            tile = Image.fromarray(np.clip(rgb[::-1],0,255).astype(np.uint8)).resize((size,size),Image.Resampling.BILINEAR)
            td = ImageDraw.Draw(tile)
            def xy(e,n):return ((e+extent)/(2*extent)*size,(extent-n)/(2*extent)*size)
            for ci in range(78):
                course=a[ident+'_course_'+str(ci)+'_en_km']
                if np.all(course.max(axis=0)>=-extent) and np.all(course.min(axis=0)<=extent):
                    td.line([xy(e,n) for e,n in course],fill=BLUE,width=2)
            for tick in [-20,0,20]:
                px,py = xy(tick,tick)
                td.line((px,0,px,size),fill='#8e9783',width=1)
                td.line((0,py,size,py),fill='#8e9783',width=1)
            td.line((0,size/2,size,size/2),fill=RED,width=3)
            td.rectangle((7,size/2-36,75,size/2-4),fill=BG)
            td.text((14,size/2-35),'W-E',font=font(22,True),fill=RED)
            # Black tick marks delimit the E-W profile, rather than an invented flow arrow.
            td.line((size/2,size/2-9,size/2,size/2+9),fill=RED,width=3)
            nx=size-37
            td.rectangle((nx-25,14,nx+25,124),fill=BG)
            td.text((nx,35),'N',font=font(24,True),fill=INK,anchor='mm')
            td.line((nx,106,nx,58),fill=INK,width=3)
            td.polygon([(nx,49),(nx-8,67),(nx+8,67)],fill=INK)
            bl=20/(2*extent)*size
            td.rectangle((18,size-72,40+bl,size-13),fill=BG)
            td.line((30,size-28,30+bl,size-28),fill=INK,width=4)
            td.text((30,size-64),'20 km',font=font(24),fill=INK)
            im.paste(tile,(x0,top));d.rectangle((x0,top,x0+size,top+size),outline=INK,width=2)
            text(x0,top+size+12,f'Height colours {lo:.0f}-{hi:.0f} m | 50 m contours | 20 km grid',24)
        text(x0,2392,f'Additional hillside lowering: up to {row["additional_lowering_max_m"]:.0f} m',28,True)
        text(x0,2435,'W-E SECTION | elevations above sea datum (m)',25,True)
        gx=x0+65;gy=2510;gw=850;gh=285
        ss=a[ident+'_section_distance_km'];before=a[ident+'_section_cut_m'];after=a[ident+'_section_graded_m'];ww=a[ident+'_section_water_m']
        zlo=np.floor(min(before.min(),after.min())/100)*100;zhi=np.ceil(max(before.max(),after.max())/100)*100
        def graph(z):return [(gx+(t+extent)/(2*extent)*gw,gy+gh-(h-zlo)/(zhi-zlo)*gh) for t,h in zip(ss,z)]
        for tick in np.linspace(zlo,zhi,5):
            yy=gy+gh-(tick-zlo)/(zhi-zlo)*gh
            d.line((gx,yy,gx+gw,yy),fill='#d8d2c5',width=1)
            d.text((gx-10,yy),f'{tick:.0f}',font=font(21),fill=INK,anchor='rm')
        d.line(graph(before),fill='#9a8267',width=4)
        d.line(graph(after),fill=GREEN,width=4)
        wp=graph(ww)
        for i in range(len(ss)-1):
            if np.isfinite(ww[i:i+2]).all():d.line(wp[i:i+2],fill=BLUE,width=5)
        d.rectangle((gx,gy,gx+gw,gy+gh),outline=INK,width=2)
        for tick in [-40,-20,0,20,40]:
            xx=gx+(tick+extent)/(2*extent)*gw
            d.text((xx,gy+gh+12),str(tick)+' km',font=font(21),fill=INK,anchor='mt')
        text(x0,2473,'Brown: accepted cuts | green: graded land | blue: water',23)
    text(65,2860,'LOCATION ALONG THE CONNECTED RIVER',27,True)
    box=(65,2915,1070,3170);d.rectangle(box,fill='#e3dac3',outline=INK,width=2)
    paths=[a['locator_'+str(i)+'_en_km'] for i in range(78)];allpoints=np.concatenate(paths);mn=allpoints.min(axis=0);mx=allpoints.max(axis=0)
    scale=min(860/(mx[0]-mn[0]),165/(mx[1]-mn[1]));ox=(box[0]+box[2])/2-(mn[0]+mx[0])/2*scale;oy=(box[1]+box[3])/2+(mn[1]+mx[1])/2*scale+12
    def locate(pt):return ox+pt[0]*scale,oy-pt[1]*scale
    for path in paths[1:]:d.line([locate(pt) for pt in path],fill='#7faba7',width=2)
    d.line([locate(pt) for pt in paths[0]],fill=BLUE,width=4)
    text(box[0]+18,box[1]+10,'Saral to Carrand | 1,718 km main course | north up',22,True)
    for label,pt in zip('ABC',a['locator_centres_en_km']):
        xx,yy=locate(pt);d.ellipse((xx-5,yy-5,xx+5,yy+5),fill=RED)
        d.line((xx,yy,xx,yy-27),fill=RED,width=2);text(xx-8,yy-55,label,23,True,color=RED)
    for label,pt in [('Saral',paths[0][0]),('Carrand',paths[0][-1])]:
        xx,yy=locate(pt);text(max(box[0]+15,min(xx-30,box[2]-110)),yy+13,label,22)
    text(1140,2860,'PROPOSED TREATMENT',28,True)
    text(1140,2910,'Grade the surrounding hills into connected shoulders and dry side valleys.',28)
    text(1140,2957,'Keep the accepted channels and inner banks; retain intervening high ground.',28)
    text(1140,3004,'Fade the added grading toward divides and unchanged outer terrain.',28)
    text(1140,3058,'One 275 x 165 km grading field covers all groups; paths extend up to 20 km.',26)
    text(1140,3105,'Native water, held lake-plain means and protected terrain remain unchanged.',26)
    text(65,3192,'Each column uses matching scales. Stream centre lines are enlarged for visibility. The broader grading is the new design; the canyon cuts are already accepted.',24)
    dest=report.parent/'SARAL_VALLEY_GRADE_REVIEW_v1.png';im.save(dest)
    out=report.parent/'SARAL_VALLEY_GRADE_REVIEW_v1.json'
    rec=dict(inputs=p['inputs'],plate=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),question='Accept this surrounding mountain and hill grading into the tributary valleys, with the channels and inner canyon banks retained?',options=['Accept surrounding valley grading','Adjust the surrounding slopes'],approved=False,terrain_adopted=False,scope=c['scope'])
    write_new_json(out,rec);write_new_json(report,dict(passed=True,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),plate=rec['plate']))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
