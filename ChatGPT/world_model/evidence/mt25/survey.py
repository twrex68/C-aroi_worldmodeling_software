import numpy as np
from scipy.ndimage import binary_erosion
from world_model.production_research.valley_refinement import round_banks

def scan(z,active,spacing):
    d=np.zeros_like(z)
    for a,b in ((1,0),(0,1),(1,1),(1,-1)):
        lower=np.minimum(np.roll(z,(a,b),(0,1)),np.roll(z,(-a,-b),(0,1)))
        np.maximum(d,(lower-z)*50/np.hypot(a*spacing[0],b*spacing[1]),out=d)
    d[~binary_erosion(active,np.ones((3,3)))]=0
    return d

def report(z,active,editable,spacing):
    d=scan(z,active,spacing)
    flags=d>30
    free=binary_erosion(editable,np.ones((3,3)))
    return dict(count=int(flags.sum()),locked_floor=int((flags&~editable).sum()),
        all_free=int((flags&free).sum()),worst=float(d.max()),over40=int((d>40).sum()))

def diagnose(g,z,active,domain,fixed,spacing):
    free=domain&~fixed
    rounded=round_banks(z,free,spacing)
    d=scan(z,active,spacing)
    after=scan(rounded,active,spacing)
    m=(after>30)
    both=binary_erosion(free,np.ones((3,3)))
    info=dict(parent=report(z,active,free,spacing),rounded=report(rounded,active,free,spacing),
            same=int(((d>30)&m).sum()),pin=int((m&fixed).sum()),edge=int((m&~domain).sum()),
            changed=int((rounded!=z).sum()))
    ids=np.flatnonzero(m)
    def patch(a,i):
        y,x=divmod(int(i),z.shape[1])
        return a[y-1:y+2,x-1:x+2].round(2).tolist()
    info['examples']=[dict(h=patch(z,i),after=patch(rounded,i),free=patch(free.astype(int),i)) for i in ids[np.argsort(-after.ravel()[ids])][:3]]
    g['save']('TRACE.json',info)

from numba import njit

@njit
def deviation(starts,to,w,dy,dx):
    out=np.full(starts.size,np.nan)
    for k in range(len(starts)):
        n=starts[k]
        pts=np.zeros((31,2))
        s=0.
        station=1
        while station<=30:
            j=to[n]
            if j==n:break
            y,x=n//w,n%w
            a,b=j//w-y,j%w-x
            ds=np.hypot(dy*a,dx*b)
            while station<=30 and station*100<=s+ds:
                t=(station*100-s)/ds
                pts[station,0]=(y-starts[k]//w+t*a)*dy
                pts[station,1]=(x-starts[k]%w+t*b)*dx
                station+=1
            s+=ds
            n=j
        if station>30:
            u,v=pts[-1]
            out[k]=np.max(np.abs(pts[:,0]*v-pts[:,1]*u))/max(1.,np.hypot(u,v))
    return out

def long_paths(g,parent,candidate,before,after,active,spacing):
    from extra106 import accumulate
    from show106 import shade,label,INK,ACC,BG
    from PIL import Image
    from scipy.ndimage import uniform_filter,distance_transform_edt
    dy,dx=spacing
    h,w=active.shape
    interior=binary_erosion(active,np.ones((3,3)))
    valid=np.flatnonzero(interior)
    stats={}
    for name,z,code in [('C-024',parent,before),('C-025',candidate,after)]:
        to=np.arange(z.size)
        to[valid]+=np.array([0,-w,w,-1,1,-w-1,-w+1,w-1,w+1])[code.ravel()[valid]]
        flux=accumulate(np.full(z.size,dx*dy),to,valid[np.argsort(-z.ravel()[valid])])
        starts=valid[flux[valid]>=1e6]
        d=deviation(starts,to,w,dy,dx)
        stats[name]=dict(paths=int(np.isfinite(d).sum()),within100=int((d<100).sum()),
             straight_pct=float(100*np.mean(d[np.isfinite(d)]<100)),deviation_m=np.nanpercentile(d,[5,50,95]).tolist())
        if name=='C-024':
            score=np.zeros_like(z)
            score.ravel()[starts[d<100]]=1
    ry,rx=round(4500/dy),round(6500/dx)
    score=uniform_filter(score,size=(ry,rx))
    score[distance_transform_edt(active,sampling=spacing)<8200]=-1
    page=Image.new('RGB',(2080,1620),BG)
    label(page,32,16,'Stamp 106    /    Long valley corridors',46,True)
    label(page,32,84,'13 × 9 km    •    Two concentrations of straight 3 km paths on C-024    •    Identical lighting and scale',24)
    for j,name in enumerate(stats):
        label(page,32+j*1025,132,name,32,True,ACC if j else INK)
    sites=[]
    for i in range(2):
        y,x=np.unravel_index(score.argmax(),score.shape)
        assert score[y,x]>=0
        sites.append([int(y),int(x)])
        for j,z in enumerate((parent,candidate)):
            a=z[y-ry:y+ry,x-rx:x+rx]
            page.paste(Image.fromarray(shade(a,dy,dx)).resize((1000,692),Image.Resampling.BICUBIC),(32+j*1025,186+i*710))
        score[max(0,y-2*ry):y+2*ry,max(0,x-2*rx):x+2*rx]=-1
    stats['centres']=sites
    g['save']('LONG.json',stats)
    page.save(g['out']/'LONG.png')
    page.resize((1040,810)).save(g['out']/'long_small.png')
