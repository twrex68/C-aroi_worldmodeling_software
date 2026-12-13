"""Sample the largest local contributing area per 3 by 3 sector, before inspecting any cuts."""
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image,ImageDraw,ImageFont

def sections(d,out,save):
    H,W=d['area'].shape
    ns,ew=float(d['ns']),float(d['ew'])
    Y,X=np.indices((H,W))
    distance=np.linspace(-1000,1000,101)
    fields=['retained','proposed','final']
    colors=['#273a3a','#b86b37','#047f91']
    im=Image.new('RGB',(1710,1280),'#f8f6f1')
    g=ImageDraw.Draw(im)
    def text(x,y,value,size=19,c='#213739',b=False):
        g.text((x,y),value,font=ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if b else 'segoeui')+'.ttf',size),fill=c)
    text(46,21,'Stamp 106    /    Valley sections',34,b=True)
    text(46,77,'Largest contributing channel in each sector, at least 1 km inside the frame. Each section spans 2 km normal to local flow.',22)
    for j,label in enumerate(['Retained','Landlab before route protection','Landlab after route protection']):
        x=[49,365,950][j]
        g.line((x,137,x+55,137),fill=colors[j],width=4)
        text(x+66,122,label,22,colors[j],True)
    results=[]
    for i in range(9):
        r,c=divmod(i,3)
        inside=(Y*3//H==r)&(X*3//W==c)&(Y>=22)&(Y<H-22)&(X>=26)&(X<W-26)
        y,x=np.unravel_index(np.argmax(np.where(inside,d['area'],0)),inside.shape)
        y1,x1=divmod(d['receivers'][y,x],W)
        v=np.array([(x1-x)*ew,-(y1-y)*ns])
        normal=v/np.linalg.norm(v)
        path=np.array([y,x])[:,None]+distance[None,:]*(normal/[ns,ew])[:,None]
        profiles=np.array([map_coordinates(d[k],path,order=1) for k in fields])
        loss=profiles[0]-profiles[2]
        results.append(dict(sector=i+1,row=int(y),col=int(x),local_km2=float(d['area'][y,x]*1e-6),
            centre_cut_m=float(loss[50]),max_cut_m=float(loss.max()),raw_centre_cut_m=float(profiles[0,50]-profiles[1,50]),
            offsets_m=distance.tolist(),elevations_m=dict(zip(fields,profiles.tolist()))))
        left,top=87+552*c,231+331*r
        lo=np.floor(profiles.min()/10)*10
        hi=np.ceil(profiles.max()/10)*10
        text(left-40,top-47,f'{i+1:02}     {d["area"][y,x]/1e6:.1f} km²     /     centre cut {loss[50]:.2f} m',20,b=True)
        for level in [lo,(lo+hi)/2,hi]:
            py=top+192*(hi-level)/(hi-lo)
            text(left-48,py-11,f'{level:.0f}',15)
            g.line((left,py,left+450,py),fill='#d1d4cd')
        g.line((left+225,top,left+225,top+192),fill='#b2b9b4')
        for values,col,thick in zip(profiles,colors,[6,4,2]):
            g.line(list(zip(left+225+distance*.225,top+192*(hi-values)/(hi-lo))),fill=col,width=thick)
        for u,msg in [(0,'−1 km'),(210,'Axis'),(403,'+1 km')]:text(left+u,top+204,msg,16)
    text(46,1193,'Elevations in metres. Each plot uses its own vertical range. The lines overlap where changes are small.',20)
    text(46,1231,'Sectors run west to east, starting in the north. Areas include only inflow originating within the comparison window.',19)
    im.save(out/'SECTIONS.png')
    im.resize((855,640),Image.Resampling.LANCZOS).save(out/'PREVIEW.png')
    save('SECTIONS.json',results)
