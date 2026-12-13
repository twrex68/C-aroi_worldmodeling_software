"""Map the actual marine strip with matched scales and a section from the sill."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from scipy.ndimage import distance_transform_edt

def draw(surface,out,save,digest,water):
    with np.load(surface) as f:d=dict(f)
    xy=d['guide_axis_projected_xy']
    arc=d['guide_geodesic_station_m']/1000
    br=float(d['guide_outer_break_axis_station_m'])/1000
    bed=d['axis_values'][0]
    apron=d['apron_bed']
    basin=d['basin_bed']
    bank=d['bank_xy']
    b=d['basin_xy']
    tr=d['outer_transform']
    outer=np.column_stack([tr[2]+250*(d['outer_cols']+.5),tr[5]-250*(d['outer_rows']+.5)])
    bg='#f6f4ee'
    ink='#153745'
    teal='#067f80'
    rust='#b35222'
    im=Image.new('RGB',(1920,1540),bg)
    g=ImageDraw.Draw(im)
    def label(x,y,s,size=22,color=ink,bold=False):
        font=ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',size)
        g.text((x,y),s,fill=color,font=font)
    def palette(depth,scale):
        return np.stack([np.interp(depth/scale,[0,.3,1],v) for v in ([139,35,12],[211,140,45],[204,155,77])],-1).astype('uint8')
    def chart(x,y,w,h,center,pitch,zoom=False):
        left,top=center+np.array([-w,h])*pitch/2
        xx=left+pitch*(np.arange(w)+.5)
        yy=top-pitch*(np.arange(h)+.5)
        points=np.stack(np.meshgrid(xx,yy),-1)
        rgb=np.where(water(points)[...,None],[214,229,230],[202,193,165]).astype('uint8')
        def paint(pts,depth,solid=False):
            a=np.floor((pts[...,0]-left)/pitch).astype(int)
            c=np.floor((top-pts[...,1])/pitch).astype(int)
            ok=(a>=0)&(a<w)&(c>=0)&(c<h)
            rgb[c[ok],a[ok]]=[226,151,66] if solid else palette(-depth[ok],3900)
        rel=points-xy[-1]
        s=rel@d['basin_direction']
        v=rel@d['basin_normal']
        hit=(abs(v)<=32000)&(s>=0)&(s<=256000)
        values=basin[np.rint(v[hit]/1000).astype(int)+32,np.maximum(0,np.rint(s[hit]/1000).astype(int)-32)]
        mask=s[hit]<32000
        values[mask]=apron[np.rint(v[hit][mask]/250).astype(int)+128,np.rint(s[hit][mask]/250).astype(int)+32]
        rgb[hit]=palette(-values,3900)
        paint(outer,d['outer_fields'][0])
        paint(bank,d['bank_bed'],True)
        im.paste(Image.fromarray(rgb),(x,y))
        def screen(p):return x+(p[0]-left)/pitch,y+(top-p[1])/pitch
        for point,letter in [(xy[0],'A'),(xy[np.argmin(abs(arc-br))],'B'),(b[32,-1],'C')]:
            u,v=screen(point)
            if x+15<u<x+w-15 and y+15<v<y+h-15:
                g.ellipse((u-14,v-14,u+14,v+14),fill=ink,outline='white',width=2)
                label(u-6,v-13,letter,17,'white',True)
        length=50000 if zoom else 100000
        g.line((x+25,y+h-25,x+25+length/pitch,y+h-25),fill=ink,width=4)
        label(x+25,y+h-59,str(length//1000)+' km',18,ink,True)
    label(43,20,'R13    /    From the fjord sill to the deep basin',42,ink,True)
    label(1490,36,'C-018     •     Provisional seabed',23,teal,True)
    label(45,91,'Southeastern route    /    Northern LP projection    /    Muted blue shows surrounding water. Ochre marks the new shelf banks.',23)
    allpts=np.vstack([outer,b.reshape(-1,2)])
    chart(45,158,905,680,(allpts.min(0)+allpts.max(0))/2,max(np.ptp(allpts,axis=0)/[832,598]))
    chart(976,158,895,680,xy[np.argmin(abs(arc-br+14))],320,True)
    label(45,853,'A   Outer face, 24 km from sill        B   Shelf break        C   Basin end',22,ink,True)
    label(977,853,'Shelf break    /    Both maps use the same depth scale.',21)
    label(45,926,'Longitudinal section     /     depth below the 0 m water surface',27,ink,True)
    label(1450,931,'Vertical scale exaggerated',20)
    X=lambda v:155+v*1.19
    Y=lambda m:1020-m*.083
    for m in range(0,4001,1000):
        yp=Y(-m)
        g.line((155,yp,1821,yp),fill='#bccdcb')
        label(54,yp-16,f'{m:,} m',18)
    for q in range(0,1401,200):
        label(X(q)-12,1367,f'{q}',18)
    label(148,1403,'Distance from sill (km)    /    projected distance beyond the inherited chart',19)
    def line(x,y,color):
        g.line(list(zip(X(x),Y(y))),fill=color,width=4)
    line(np.r_[0,24+arc],np.r_[-170,bed],teal)
    line(np.r_[24+arc[-1]+d['apron_along'][32:]/1000,24+arc[-1]+d['basin_along'][9:]/1000],
        np.r_[apron[128,32:],basin[32,9:]],rust)
    label(204,1075,'Inherited shelf and trough',21,teal,True)
    label(1005,1173,'B    406 m at break',21,teal,True)
    label(985,1220,'Slope    1,258 m',21,rust,True)
    label(1468,1274,'C    3,827 m',21,rust,True)
    label(45,1468,'Northern control    /    The other R13 trough fades into its shelf. Both sills remain 170 m below sea level.',23,ink,True)
    im.save(out/'COMPARISON.png')
    im.resize((960,770),Image.Resampling.LANCZOS).save(out/'PREVIEW.png')
    # The 50 m charts run along/across the registered local axes.
    im=Image.new('RGB',(1690,940),bg)
    g=ImageDraw.Draw(im)
    label(40,24,'R13    /    Two coastal sills at 50 m',38,ink,True)
    label(40,91,'Local frames    /    The sea lies to the right. Each panel spans 24 km. The centre ring marks the fixed sill.',23)
    for i,tag in enumerate(['1mouth_','2mouth_']):
        left=40+820*i
        label(left,148,['01    Northern opening','02    Southeastern opening'][i],25,ink,True)
        z=d[tag+'bed_m']
        wet=d[tag+'wet']
        rgb=np.where(wet[...,None],[214,229,230],[202,193,165]).astype('uint8')
        good=np.isfinite(z)
        rgb[good]=palette(-z[good],200)
        im.paste(Image.fromarray(rgb).resize((645,645),Image.Resampling.NEAREST),(left,202))
        u=left+322
        g.ellipse((u-10,514,u+10,534),outline='white',width=3)
        g.line((left+32,812,left+166,812),fill=ink,width=4)
        label(left+32,771,'5 km',20,ink,True)
        label(left+664,202,'Depth',18,ink,True)
        for j in range(201):
            color=tuple(map(int,palette(np.array(j),200)))
            g.line((left+676,248+j*2,left+692,248+j*2),fill=color,width=2)
        for v in [0,50,100,150,200]:
            label(left+701,233+2*v,str(v)+' m',17)
    label(40,878,'Pale blue indicates water outside the carved bed. Tan shows excluded land. Both sills lie 170 m below the fixed sea surface.',21)
    im.save(out/'MOUTHS.png')
    im.resize((845,470),Image.Resampling.LANCZOS).save(out/'MOUTHS_small.png')
    save('CLAIMS.json',dict(candidate='C-018',changed='Add two shelf flanks and carry the southeastern R13 bed to a provisional basin.',
        expect_visible=[dict(where='Southeastern break and outer face',what='The new shelf banks flank the inherited trough. A steep slope levels out on the basin floor.')],
        expect_measured=[dict(measure='new_shelf_samples',parent=0,candidate=len(bank)),
            dict(measure='axis_end_depth_m',parent=float(-bed[-1]),candidate=float(-basin[32,-1]))],
        protected_kept=['Original sills and wet masks','Northern fade','Southeastern break and signed face','Existing bed and exact zero water'],
        not_claimed='Final bathymetry, terrestrial drainage, accepted terrain or ocean-wide polygons.',
        mouths_sha256=digest(out/'MOUTHS.png'),plate_sha256=digest(out/'COMPARISON.png')))


