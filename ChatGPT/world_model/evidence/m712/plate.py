"""Matched native relief, one common height and illumination scale."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter

def draw(d,out,save,digest):
    base,z=d['retained'],d['final']
    ns,ew=map(float,(d['ns'],d['ew']))
    H,W=z.shape
    width=875
    height=round(H*ns/ew)
    bg='#f7f5ef'
    ink='#163432'
    im=Image.new('RGB',(1850,1720),bg)
    g=ImageDraw.Draw(im)
    def text(x,y,msg,size=22,bold=False,color=ink):
        font=ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',size)
        g.text((x,y),msg,font=font,fill=color)
    def relief(a,light):
        gy,gx=np.gradient(a,ns,ew)
        shade=(.70710678+light*.5*(gx+gy))/np.sqrt(1+gx**2+gy**2)
        # Continuous absolute elevation tint, common to both panels.
        tint=np.clip((a-1100)/2600,0,1)[:,:,None]
        rgb=(1-tint)*[140,160,135]+tint*[219,207,183]
        return Image.fromarray(np.clip(rgb*(.34+.89*np.maximum(0,shade))[:,:,None],0,255).astype('uint8'))
    text(36,18,'Stamp 106     /     Mountain drainage',38,True)
    text(1450,28,'C-017     •     LP  16 / 25',24,True)
    text(36,78,f'North up     /     {W*ew/1000:.1f} km east to west     ×     {H*ns/1000:.1f} km north to south     /     Native samples {ew:.2f} × {ns:.2f} m     /     True vertical scale',22)
    crop=np.s_[H//2-100:H//2+101,W//2-119:W//2+120]
    for i,(key,a,label) in enumerate([('retained',base,'A     Retained mountain'),('final',z,'B     After stream power and drainage protection')]):
        x=36+904*i
        text(x,133,label,25,True)
        for light,tag in [(1,'NW'),(-1,'SE')]:
            pic=relief(a,light)
            pic.save(out/(key+'_'+tag+'.png'))
            if light==1:
                im.paste(pic.resize((width,height),Image.Resampling.LANCZOS),(x,180))
            else:
                g.rectangle((x,1188,x+404,1592),fill='#ddded5')
                detail=Image.fromarray(np.asarray(pic)[crop])
                im.paste(detail.resize((405,405),Image.Resampling.LANCZOS),(x,1188))
        text(x,1131,'Central 10 km    /    Opposite light',22,True)
    diff=base-z
    for i,field in enumerate([base-d['proposed'],diff]):
        x=466+904*i
        text(x,1131,['Proposed cut','Retained cut after protection'][i],22,True)
        rgb=np.array([244,237,214])+(np.array([14,76,83])-[244,237,214])*np.clip(field[crop]/5,0,1)[:,:,None]
        im.paste(Image.fromarray(rgb.astype('uint8')).resize((405,405),Image.Resampling.NEAREST),(x,1188))
    text(36,1622,'Elevation loss in the central 10 km',21,True)
    for i in range(251):
        color=tuple(np.rint(np.array([244,237,214])+(np.array([14,76,83])-[244,237,214])*i/250).astype(int))
        g.line((470+i,1630,470+i,1651),fill=color)
    text(417,1622,'0 m',20)
    text(731,1622,'5 m or more',20)
    text(945,1622,'The summit, spill controls and outer two rows and columns stay fixed.',21)
    text(36,1672,'The lower panels enlarge the same central area. The upper maps use northwest light. The detail views use southeast light.',21)
    im.save(out/'COMPARISON.png')
    im.resize((925,860),Image.Resampling.LANCZOS).save(out/'PREVIEW.png')
    def pair(name,fn):
        return dict(measure=name,parent=fn(base),candidate=fn(z))
    trunk=(d['area']>=1e6)&~d['locked']
    save('CLAIMS.json',dict(candidate='C-017',changed='Apply one implicit stream-power step to the replayed mountain and limit cuts to preserve original drainage.',
        expect_visible=[dict(where='Central mountain hollows',what='Compare the short incision edges in the two lighting directions. The cut maps show where drainage protection reduces the proposed change.')],
        expect_measured=[pair('cells_lowered_1m',lambda a:int((base-a>1).sum())),pair('max_cut_m',lambda a:float((base-a).max())),
            pair('incision_m',lambda a:float(np.median((gaussian_filter(a,(250/ns,250/ew))-a)[trunk])))],
        protected_kept=['Exact summit and spill controls','Original drainage directions','Summit and signed apron marine endpoints'],
        not_claimed='Terrain approval, calibrated erosion time, replacement of the retained constructor or whole-range performance.',
        plate_sha256=digest(out/'COMPARISON.png')))

