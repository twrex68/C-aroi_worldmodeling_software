"""Compare routes at physical distances rather than counting D8 steps."""
import numpy as np
from extra106 import accumulate
from show106 import label,shade,INK,ACC,BG
from PIL import Image

def measure(z,codes,moves,dy,dx):
    h,w=z.shape
    y,x=np.indices((h,w))
    di,dj=moves[codes.astype(int)].transpose(2,0,1)
    boundary=(y==0)|(y==h-1)|(x==0)|(x==w-1)
    to=(y*w+x+np.where(boundary,0,di*w+dj)).ravel()
    area=accumulate(np.full(z.size,dy*dx),to,np.argsort(-z.ravel()))
    starts=np.flatnonzero((area>=1.e6)&(~boundary.ravel()))
    q=[starts]
    for _ in range(26):q.append(to[q[-1]])
    r=np.array(q).T
    pts=np.stack([(r%w)*dx,(r//w)*dy],axis=-1)
    s=np.cumsum(np.linalg.norm(np.diff(pts,axis=1),axis=2),axis=1)
    use=s[:,-1]>=1000
    pts=pts[use]
    s=s[use]
    def sample(m):
        j=np.argmax(s>=m,axis=1)
        i=np.arange(len(j))
        a=np.where(j==0,0,s[i,j-1])
        return pts[i,j]+(pts[i,j+1]-pts[i,j])*((m-a)/(s[i,j]-a))[:,None]
    u=sample(1000)-pts[:,0]
    norm=np.maximum(1.,np.linalg.norm(u,axis=1))
    departures=[]
    for m in range(100,1000,100):
        v=sample(m)-pts[:,0]
        departures.append(abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])/norm)
    dev=np.max(departures,axis=0)
    def angle(a,b):
        dot=np.sum(a*b,axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1))
        return np.degrees(np.arccos(np.clip(dot,-1,1)))
    c=sample(250)
    turn=angle(c-pts[:,0],sample(500)-c)
    return dict(windows=len(dev),straight_35m_pct=float(np.mean(dev<35)*100),
        deviation_m=np.percentile(dev,[10,50,90]).tolist(),sharp_60deg_pct=float(np.mean(turn>60)*100),
        turn_deg=np.percentile(turn,[50,90,99]).tolist())

def bends(g,crop,final,dest):
    dy,dx=g['ns'],g['ew'][g['core'][0]]
    stats={}
    pairs=[('C-021',crop(g['prior']),crop(g['pcodes'])),('C-022',crop(final),crop(dest))]
    im=Image.new('RGB',(1960,1670),BG)
    label(im,40,23,'Stamp 106    /    Ridges and tributaries',45,True)
    label(im,42,92,'North up    •    Matched 12.6 × 9.5 km views    •    Same illumination and elevation colours',26)
    for j,(name,z,code) in enumerate(pairs):
        stats[name]=measure(z,code,g['moves'],dy,dx)
        x=42+j*960
        label(im,x,157,name+('    /    Previous' if j==0 else '    /    Refined'),32,True,INK if j==0 else ACC)
        a=shade(z,dy,dx)
        for i,(y,r) in enumerate([(280,60),(102,476)]):
            pic=Image.fromarray(a[y:y+190,r:r+300]).resize((912,689),Image.Resampling.LANCZOS)
            im.paste(pic,(x,216+719*i))
    label(im,42,1630,'Western tributaries above    •    Upper eastern basin below    •    See the opposite light in SHOULDER.png for the central shoulder.',19)
    im.save(g['out']/'BENDS.png')
    im.resize((980,835),Image.Resampling.LANCZOS).save(g['out']/'bends_small.png')
    g['save']('BENDS.json',stats)
