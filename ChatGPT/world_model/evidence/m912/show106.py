"""Identical metric hillshades, sections and orthographic relief from saved heights."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter,distance_transform_edt
from numba import njit

BG='#f7f5ef'
INK='#173632'
ACC='#9d4627'
def label(im,x,y,txt,size=24,b=False,color=INK):
    f=ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if b else 'segoeui')+'.ttf',size)
    ImageDraw.Draw(im).text((x,y),txt,fill=color,font=f)

def shade(z,dy,dx,light=1):
    y,x=np.gradient(z,dy,dx)
    norm=np.sqrt(1+x*x+y*y)
    a=np.deg2rad(32.)
    lam=(np.sin(a)+light*np.cos(a)*(.77*x+.638*y))/norm
    # Sky visibility proxy from enclosing relief, same for all sources.
    enclosure=(gaussian_filter(z,8)-z)/370
    sky=np.clip(.36-.44*enclosure,.14,.5)
    intensity=np.clip(sky+.84*np.maximum(lam,0),.15,1.26)
    col=np.empty(z.shape+(3,),dtype=np.uint8)
    for i,key in enumerate([[131,153,184,215,232],[153,161,173,207,231],[127,133,153,190,224]]):
        v=np.interp(z,[250,1100,2050,2900,3700],key)
        col[:,:,i]=np.clip(v*intensity+(1-np.minimum(intensity,1))*[12,26,44][i],0,255)
    return col

@njit
def view(z,rgb,dy,dx,width,angle):
    # Project from south, far rows first. Interpolate between adjacent
    # samples in both dimensions. Vertical and horizontal metres match.
    H,W=z.shape
    scale=(width-1)/((W-1)*dx)
    elev=np.deg2rad(angle)
    height=int(((H-1)*dy*np.sin(elev)+4000)*scale)+5
    canvas=np.empty((height,width,3),np.uint8)
    for u in range(width):
        for v in range(height):
            canvas[v,u,0]=222
            canvas[v,u,1]=232
            canvas[v,u,2]=231
        x=u*(W-1)/(width-1)
        j=min(int(x),W-2)
        t=x-j
        last=0
        for i in range(H):
            h=z[i,j]*(1-t)+z[i,j+1]*t
            row=int((i*dy*np.sin(elev)+4000-h*np.cos(elev))*scale)
            for v in range(last if i and last<row else row,row+1):
                for k in range(3):
                    canvas[v,u,k]=rgb[i,j,k]*(1-t)+rgb[i,j+1,k]*t
            last=row
        for v in range(last+1,height):
            canvas[v,u,0]=canvas[v,u,1]=canvas[v,u,2]=48
    return canvas

def grid(g,a,lo,hi):
    h,w=a.shape[1:]
    z=np.full(tuple((np.array(hi)-lo)*[h,w]),np.nan)
    for i,q in enumerate(g['p']):
        if lo[0]<=q[0]<hi[0] and lo[1]<=q[1]<hi[1]:
            y,x=(q-lo)*[h,w]
            z[y:y+h,x:x+w]=a[i]
    return z

def draw(g,src):
    D,out=g['D'],g['out']
    dy,dx=g['ns'],g['ew'][g['core'][0]]
    with np.load(src) as f:
        final=g['z'].copy()
        final[g['stamp']]=f['height']
    old=grid(g,g['z'],[1564,2417],[1581,2452])
    new=grid(g,final,[1564,2417],[1581,2452])
    with np.load(D/'gis_r1/out/graham.npz') as f:ref=f['height']
    pictures=[]
    for key,z in [('Prior',old),('Rebuilt',new),('Graham',ref)]:
        assert np.isfinite(z).all()
        for sun in [1,-1]:
            a=shade(z,dy,dx,sun)
            tag=key+('_NW' if sun==1 else '_SE')
            Image.fromarray(a).save(out/(tag+'.png'))
            if sun==1:
                pic=Image.fromarray(a).resize((875,round(765*dy/dx)),Image.Resampling.LANCZOS)
                pictures.append(pic)
                ob=Image.fromarray(view(z,a,dy,dx,2240,14.))
                ob.save(out/(key+'_oblique.png'))
    im=Image.new('RGB',(2775,1600),BG)
    label(im,40,24,'Stamp 106    /    Mountain relief',45,True)
    label(im,42,95,'Same 36.6 × 38.2 km window and light      •      North up      •      41.85 × 49.91 m samples      •      1× vertical scale',26)
    for j,(key,title) in enumerate(zip(['Prior','Rebuilt','Graham'],['01    Original mountain    /    LS45','02    Reconstruction    /    C-019','03    Reference    /    Pinaleño Mountains, Arizona'])):
        left=40+910*j
        label(im,left,162,title,28,True,ACC if j==1 else INK)
        im.paste(pictures[j],(left,215))
        with Image.open(out/(key+'_oblique.png')) as o:
            im.paste(o.resize((875,round(o.height*875/o.width)),Image.Resampling.LANCZOS),(left,1170))
    label(im,40,1517,'Lower views look north from 14° above the horizon. Shading and elevation colours are identical across all three surfaces. No river overlay.',24)
    label(im,40,1557,'Earth reference    /    USGS 3DEP 1 arc-second elevations resampled to the stamp grid. The reference includes adjacent lowland.',20)
    im.save(out/'COMPARISON.png')
    im.resize((1110,640),Image.Resampling.LANCZOS).save(out/'PREVIEW.png')
    full=grid(g,final,[1533,2396],[1607,2495])
    missing=~np.isfinite(full)
    if missing.any():
        ids=distance_transform_edt(missing,return_distances=False,return_indices=True)
        full=full[tuple(ids)]
    rgb=shade(full,dy,dx)
    rgb[missing]=[227,228,219]
    pane=Image.fromarray(rgb).resize((1480,round(1480*full.shape[0]*dy/(full.shape[1]*dx))),Image.Resampling.LANCZOS)
    wide=Image.new('RGB',(1560,pane.height+202),BG)
    label(wide,40,20,'Stamp 106    /    Summit to lowland',39,True)
    label(wide,42,82,'Full footprint    •    103.6 × 166.2 km at centre latitude    •    North up    •    Pale grey marks missing context',21)
    wide.paste(pane,(40,130))
    label(wide,40,pane.height+150,'C-019    /    Native mountain samples and unchanged surrounding elevations',21)
    wide.save(out/'WHOLE.png')
    wide.resize((490,round(wide.height*490/wide.width)),Image.Resampling.LANCZOS).save(out/'SMALL.png')
    g['save']('CLAIMS.json',dict(candidate='C-019',changed='Replace the radial upper body with connected relief shaped by repeated fluvial incision and slope limits.',
        expect_visible=[dict(where='Original C-017 footprint',what='Check continuity of tributaries, steep flanks, secondary divides and summit definition under both lights.')],
        expect_measured=[dict(measure='slope_p90_deg',parent=float(np.percentile(np.degrees(np.arctan(np.hypot(*np.gradient(old,dy,dx)))),90)),
        candidate=float(np.percentile(np.degrees(np.arctan(np.hypot(*np.gradient(new,dy,dx)))),90)))],
        protected_kept=['Drawn summit','Marine witnesses','Spill heights and unchanged outside terrain'],
        not_claimed='Author acceptance, new range class, physical erosion age or generalization.',
        plate_sha256=g['digest'](out/'COMPARISON.png')))
