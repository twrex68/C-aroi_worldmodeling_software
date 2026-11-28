"""Draw a single paired plate. Each source cell supplies exactly one map pixel, in both panels."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from scout import *
from world_model.obligations import declared

def colors(v,stops,rgb):
    return np.stack([np.interp(v,stops,np.asarray(rgb)[:,k]) for k in range(3)],axis=-1)

def paint(data,marine,fresh):
    bed,water=data;wet=water!=-9999;dry=(~wet)&(bed!=-9999);known=wet|dry
    land=np.array([225,224,204]);sea=np.array([196,211,210])
    image=np.broadcast_to(land,(*bed.shape,3)).astype(float).copy()
    image[marine|fresh]=sea
    palette=np.array([[177,215,202],[133,196,191],[89,164,174],[58,133,153],[39,106,132],[28,83,114],[21,65,94]])
    image[wet]=colors((-bed)[wet],[0,10,30,55,80,105,130],palette)
    ground=np.array([[190,188,154],[169,170,138],[146,153,125],[143,143,124],[160,154,138],[187,179,160],[218,211,191]])
    image[dry]=colors(bed[dry],[0,80,200,330,500,675,900],ground)
    # A common physical normal and light in both panes. Missing terrain cannot cast shadows.
    for mask in [wet,dry]:
        if not mask.any():continue
        fill=bed[tuple(ndimage.distance_transform_edt(~mask,return_distances=False,return_indices=True))]
        dy,dx=np.gradient(fill,50.,50.)
        nz=1/np.sqrt(1+dx*dx+dy*dy)
        shade=(.42*dx+.57*dy+.70)*nz
        illum=np.clip(1+.64*(shade-.70),.58,1.27)
        image[mask]*=illum[mask,None]
        if mask is wet:spacing=25.;amount=.10
        else:spacing=100.;amount=.105
        i=np.floor(fill/spacing).astype(int)
        contour=mask&(((np.roll(i,1,axis=0)!=i)&np.roll(mask,1,axis=0))|((np.roll(i,1,axis=1)!=i)&np.roll(mask,1,axis=1)))
        image[contour]*=1-amount
    return Image.fromarray(np.uint8(np.clip(image,0,255)))

def main(a):
    declared.require_inside("lp",[0,0,7572,8192],root=Path(os.environ["CEAROI_ROOT"]))
    rec=load_json(sorted(HERE.glob('build_r*/out/BUILD.json'))[-1])
    chk=load_json(sorted(HERE.glob('check_r*/out/CHECK.json'))[-1]);assert chk['release']==rec['release']
    prod=rec['paths'];palette={'paper':(247,246,239),'ink':(36,51,53),'muted':(81,95,94),'line':(186,191,175)}
    with np.load(STORE/prod[2]) as f:marine,fresh=f['native_marine'],f['fresh']
    panels=[]
    for path in prod[:2]:
        with rasterio.open(STORE/path) as src:panels.append(paint(src.read(),marine,fresh));aff=src.transform;w=src.width;h=src.height
    margin=36;gap=24;W=2*w+margin*2+gap;top=165;H=top+h+231
    plate=Image.new('RGB',(W,H),palette['paper']);draw=ImageDraw.Draw(plate)
    fontdir=Path('C:/Windows/Fonts')
    def f(n,bold=False,serif=False):
        return ImageFont.truetype(str(fontdir/(('georgiab.ttf' if bold else 'georgia.ttf') if serif else ('segoeuib.ttf' if bold else 'segoeui.ttf'))),n)
    def tx(x,y,s,n=15,col='ink',bold=False,serif=False,anchor=None):
        draw.text((x,y),s,font=f(n,bold,serif),fill=palette[col],anchor=anchor)
    tx(margin,22,'NORTHERN LP   /   PLATE F3',14,'muted',True)
    tx(margin,45,'Where the orange arm meets the main fjord',33,serif=True)
    tx(margin,94,'Trunk 531  ·  Branch o1605  ·  74.3993° N, 73.1864° E     |     50 m projected cell size',17,'muted')
    bx=[margin,margin+w+gap]
    ref=chk['selected_section'];offsets=np.asarray(chk['projected_offsets_m']);centre=int(np.argmin(abs(offsets)))
    ix=[]
    for prof in ref['profiles']:
        mask=np.asarray([z is not None for z in prof['wet_bed_m']])
        ix.append((np.flatnonzero(~mask[:centre])[-1],centre+1+np.flatnonzero(~mask[centre+1:])[0]))
    lo=max(0,min(a for a,b in ix)-5);hi=min(len(offsets)-1,max(b for a,b in ix)+5)
    for k,(x,img) in enumerate(zip(bx,panels)):
        tx(x,132,['Current terrain','Refined terrain for review'][k],19,bold=True)
        plate.paste(img,(x,top));draw.rectangle((x-1,top-1,x+w,top+h),outline=palette['line'],width=1)
        def pxy(en):return (x+(en[0]-aff.c)/50,top+(aff.f-en[1])/50)
        fx,fy=pxy(chk['source_fork_xy'])
        draw.ellipse((fx-6,fy-6,fx+6,fy+6),outline=(255,249,222),width=2)
        # Mark the actual transect without painting over the banks being compared.
        target=chk['selected_section'];xy=np.array(target['xy']);axis=np.array(target['cross_axis'])
        for dist,dd in [(offsets[lo],150),(offsets[hi],-150)]:
            a1,b1=pxy(xy+axis*dist);a2,b2=pxy(xy+axis*(dist+dd))
            draw.line((a1,b1,a2,b2),fill=(249,247,224),width=5)
            draw.line((a1,b1,a2,b2),fill=(67,52,37),width=3)
        sx,sy=x+15,top+h-19
        draw.line((sx,sy,sx+100,sy),fill=(252,250,235),width=5)
        draw.line((sx,sy,sx+100,sy),fill=(46,62,62),width=2)
        draw.line((sx,sy-4,sx,sy+2),fill=(46,62,62),width=2);draw.line((sx+100,sy-4,sx+100,sy+2),fill=(46,62,62),width=2)
        draw.text((sx,sy-20),'5 km',font=f(12,True),fill=(30,48,49),stroke_width=2,stroke_fill=(239,240,219))
    y=top+h+13
    tx(margin,y,'Ring = drawn fork. The short marks bracket the measured section below. Grid north is up.',14,'muted')
    # Same cut and axes on both profiles.
    row=y+30
    for k,x in enumerate(bx):
        pr=chk['selected_section']['profiles'][k];vals=pr['wet_bed_m'][lo:hi+1];width=w-105;gx=x+44;gy=row+26
        tx(x,row,'Bed across the '+chk['selected_section']['name']+' arm',14,bold=True)
        for level in [0,-50,-100]:
            py=gy-level*.45;draw.line((gx,py,gx+width,py),fill=(213,215,203));tx(gx-7,py,str(level),11,'muted',anchor='rm')
        points=[]
        for j,height in enumerate(vals):
            if height is not None:
                points.append((gx+width*j/(len(vals)-1),gy-height*.45))
            if (height is None or j==len(vals)-1) and points:
                if len(points)>1:draw.line(points,fill=(35,110,128),width=2)
                points=[]
        tx(gx,gy+52,f'{offsets[lo]/1000:+.1f} km',11,'muted');tx(gx+width,gy+52,f'{offsets[hi]/1000:+.1f} km',11,'muted',anchor='ra')
    base=H-53
    draw.line((margin,base-7,W-margin,base-7),fill=palette['line'])
    tx(margin,base,'Pale sage = mapped land without a bed or wall sample. Pale blue = mapped water without a sounding.',14,'muted')
    tx(margin,base+20,'Both panels use the same depth colours and lighting. Open the PNG at 100% to see one terrain cell per pixel.',14,'muted')
    name='LP-F3-fjord-junction-50m.png';path=a.out/name;plate.save(path)
    with Image.open(path) as saved:assert saved.size==(W,H)
    save(a.out/'MAP.json',dict(status='PASS',image=name,width=W,height=H,map_panes_px=[w,h],map_extent_m=[w*50,h*50],
        source_pixels_per_display_pixel=1,grid_north_up=True,review_only=True,terrain_release=rec['release'],sha256=file_identity(path)['sha256']))
if __name__=='__main__':dispatch(main)
