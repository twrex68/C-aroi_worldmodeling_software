"""Cross sections of the strongest within-window channels in nine disjoint sectors."""
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image,ImageDraw
from numba import njit
from show106 import label,grid,shade,view,INK,BG,ACC
@njit
def accumulate(a,to,order):
    for i in order:
        if i!=to[i]:a[to[i]]+=a[i]
    return a

def review(g,src):
    import base64
    out,D=g['out'],g['D']
    ns,ew=g['ns'],g['ew'][g['core'][0]]
    final=g['z'].copy()
    code=g['codes'].copy()
    with np.load(src) as f:
        final[g['stamp']]=f['height']
        code[g['stamp']]=f['codes']
    def crop(a):return grid(g,a,[1564,2417],[1581,2452])
    base,new=crop(g['z']),crop(final)
    with np.load(D/'gis_r1/out/graham.npz') as f:ref=f['height']
    a,b=g['moves'][crop(code).astype(int)].transpose(2,0,1)
    H,W=new.shape
    Y,X=np.indices(new.shape)
    boundary=(Y==0)|(Y==H-1)|(X==0)|(X==W-1)
    rec=Y*W+X+np.where(boundary,0,a*W+b)
    area=accumulate(np.full(new.size,ns*ew),rec.ravel(),np.argsort(-new.ravel())).reshape(new.shape)
    im=Image.new('RGB',(1750,1330),BG)
    label(im,50,24,'Stamp 106    /    How the valleys changed',36,True)
    label(im,50,91,'A 4 km section across the largest local channel in each sector. Heights in metres. All plots use the same terrain pair.',23)
    label(im,50,139,'Original',22,True,INK)
    label(im,238,139,'Reconstruction',22,True,ACC)
    stats=[]
    for i in range(9):
        r,c=divmod(i,3)
        eligible=(Y*3//H==r)&(X*3//W==c)&(Y>=50)&(Y<H-50)&(X>=52)&(X<W-52)
        y,x=np.unravel_index(np.argmax(area*eligible),new.shape)
        v=np.array([b[y,x]*ew,-a[y,x]*ns])
        pos=np.array([y,x])[:,None]+np.linspace(-2000,2000,201)[None,:]*(v/np.linalg.norm(v)/[ns,ew])[:,None]
        u,t=[map_coordinates(s,pos,order=1) for s in (base,new)]
        floor=np.floor(min(u.min(),t.min())/50)*50
        ceiling=np.ceil(max(u.max(),t.max())/50)*50
        left,top=110+c*563,254+r*336
        label(im,left-65,top-51,f'{i+1:02}     {area[y,x]/1e6:.1f} km²     /     change at axis {t[100]-u[100]:+.0f} m',20,True)
        for h in (floor,(floor+ceiling)/2,ceiling):
            py=top+198*(ceiling-h)/(ceiling-floor)
            label(im,left-57,py-12,f'{h:.0f}',17)
            ImageDraw.Draw(im).line((left,py,left+448,py),fill='#b7c2bb')
        draw=ImageDraw.Draw(im)
        draw.line((left+224,top,left+224,top+198),fill='#bbbbae')
        for series,color in [(u,INK),(t,ACC)]:
            draw.line(list(zip(np.linspace(left,left+448,201),top+198*(ceiling-series)/(ceiling-floor))),fill=color,width=3)
        for offset,txt in [(0,'−2 km'),(202,'Axis'),(399,'+2 km')]:label(im,left+offset,top+210,txt,17)
        stats.append(dict(y=int(y),x=int(x),area_km2=float(area[y,x]/1e6),prior=u.tolist(),final=t.tolist()))
    label(im,50,1250,'Sectors run west to east from the north. Areas omit inflows from outside the window. Each plot uses its own vertical range.',19)
    label(im,50,1283,'The section follows the new channel normal. The original river can lie elsewhere. A lower axis alone does not prove a better valley.',19)
    im.save(out/'SECTIONS.png')
    g['save']('SECTIONS.json',stats)
    im=Image.new('RGB',(1820,1390),BG)
    label(im,35,20,'Central 10 km    /    Opposing light',35,True)
    for j,(s,name) in enumerate([(base,'Original'),(new,'Reconstruction'),(ref,'Pinaleño reference')]):
        label(im,35+600*j,94,name,24,True)
        for k,light in enumerate([1,-1]):
            rgb=shade(s,ns,ew,light)
            im.paste(Image.fromarray(rgb[282:483,318:557]).resize((555,555),Image.Resampling.LANCZOS),(35+600*j,148+580*k))
    label(im,35,1310,'Northwest light above, southeast light below. Each panel enlarges the same central 239 × 201 native samples.',22)
    im.save(out/'DETAIL.png')
    im.resize((910,695),Image.Resampling.LANCZOS).save(out/'detail_small.png')
    # A true-scale view across the full eastern and western apron.
    wide=grid(g,final,[1534,2396],[1606,2494])
    rgb=shade(np.nan_to_num(wide),ns,ew)
    rgb[~np.isfinite(wide)]=[216,226,226]
    raw=view(np.nan_to_num(wide).T.copy(),rgb.transpose(1,0,2).copy(),ew,ns,3200,9.)
    Image.fromarray(raw).save(out/'PROFILE.png')
    if (D/'terrain.html.in').exists():
        text=(D/'terrain.html.in').read_text(encoding='utf8')
        for k,s in enumerate([base,new,ref]):
            text=text.replace('DATA_'+str(k),base64.b64encode(s.astype('<f4').tobytes()).decode('ascii'))
        (out/'VIEW.html').write_text(text,encoding='utf8')
