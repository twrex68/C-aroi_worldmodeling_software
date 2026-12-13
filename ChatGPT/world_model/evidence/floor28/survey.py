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
    from extra106 import accumulate
    from show106 import shade
    from PIL import Image
    dy,dx=spacing
    w=z.shape[1]
    ids=np.flatnonzero(domain)
    to=np.arange(z.size)
    to[ids]+=np.array([0,-w,w,-1,1,-w-1,-w+1,w-1,w+1])[g['diagnostic_codes'].ravel()[ids]]
    flux=accumulate(np.full(z.size,dy*dx),to,ids[np.argsort(-z.ravel()[ids])]).reshape(z.shape)/1e6
    rows=[]
    for n,(r,c) in enumerate(g['read'](g['E']/'mt25/build_r2/out/LONG.json')['centres']):
        ys=slice(r-90,r+90)
        xs=slice(c-155,c+155)
        im=shade(z[ys,xs],dy,dx)
        im[flux[ys,xs]>3]=[25,110,230]
        im[fixed[ys,xs]]=[240,40,10]
        Image.fromarray(im).resize((930,645),Image.Resampling.NEAREST).save(g['out']/f'FLOW{n}.png')
        for y in range(r-80,r+81,20):
            x=c-155+np.argmin(z[y,xs])
            rows.append([n,y,int(x),round(float(flux[y,x]),2),int(fixed[y,x-20:x+21].sum()),z[y,x-20:x+21:2].round().astype(int).tolist()])
    g['save']('TRACE.json',rows)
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
    for name,z,code in [('C-026',parent,before),('C-028',candidate,after)]:
        to=np.arange(z.size)
        to[valid]+=np.array([0,-w,w,-1,1,-w-1,-w+1,w-1,w+1])[code.ravel()[valid]]
        flux=accumulate(np.full(z.size,dx*dy),to,valid[np.argsort(-z.ravel()[valid])])
        starts=valid[flux[valid]>=1e6]
        d=deviation(starts,to,w,dy,dx)
        stats[name]=dict(paths=int(np.isfinite(d).sum()),within100=int((d<100).sum()),
             straight_pct=float(100*np.mean(d[np.isfinite(d)]<100)),deviation_m=np.nanpercentile(d,[5,50,95]).tolist())
        if name=='C-026':
            from world_model.production_research.valley_refinement import _walk
            from scipy.ndimage import map_coordinates
            from world_model.production_research.valley_refinement import _graph
            head=_graph(valid[np.argsort(-z.ravel()[valid])],to,np.full(z.size,dy*dx))
            ids=valid[flux[valid]>=12.e6]
            radius=np.full(len(ids),400.)
            step=np.array([dy,dx])[:,None]
            delta=(_walk(ids,to,w,dy,dx,radius)-_walk(ids,head,w,dy,dx,radius))*step
            ok=np.hypot(*delta)>600
            xy=np.array(np.divmod(ids[ok],w))
            normal=np.array([-delta[1,ok],delta[0,ok]])/np.hypot(*delta[:,ok])/step
            def section(a):
                return np.stack([map_coordinates(a,xy+normal*d,order=1) for d in range(-1000,1001,50)],axis=1)
            ok=section(active.astype(float)).min(1)>.99
            def wall(a):
                p=section(a)[ok]
                return np.stack([p[:,19::-1],p[:,21:]],axis=1)-p[:,20,None,None]
            profiles=[wall(q) for q in (parent,candidate)]
            use=(profiles[0][:,:,10:18].mean(2)>180).all(1)
            def measures(p):
                p=p[use]
                step=np.diff(p,n=2,axis=2)
                overlap=np.abs(p[:,0,4:16]-p[:,1,4:16]).mean(1)
                return dict(sections=len(p),step95_m=float(np.percentile(abs(step),95)),
                    side_difference_m=float(np.median(overlap)),near_mirror_pct=float(100*np.mean(overlap<30)),
                    rise_600m=float(np.median(p[:,:,11])))
            g['save']('WALLS.json',dict(parent=measures(profiles[0]),candidate=measures(profiles[1])))
            # Compare abrupt cross-floor slope changes and excess height
            # along the exact same routed edges on all three surfaces.
            def floor_check(a):
                q=section(a)[ok][use,15:26]
                turn=np.abs(np.diff(q,n=2,axis=1)).max(1)
                u=ids[to[ids]!=ids]
                v=to[u]
                gy,gx=np.gradient(a,dy,dx)
                jump=np.hypot(gy.ravel()[u]-gy.ravel()[v],gx.ravel()[u]-gx.ravel()[v])
                return dict(section_step_m=np.percentile(turn,[50,95,99]).tolist(),
                     gradient_jump=np.percentile(jump,[50,95,99]).tolist(),
                     edges=int(u.size),jump_above_half_pct=float(np.mean(jump>.5)*100))
            g['save']('FLOORS.json',{key:floor_check(a) for key,a in
                   [('C-026',parent),('C-027',g['rejected']),('C-028',candidate)]})
            score=np.zeros_like(z)
            score.ravel()[starts[d<100]]=1
    ry,rx=round(4500/dy),round(6500/dx)
    score=uniform_filter(score,size=(ry,rx))
    score[distance_transform_edt(active,sampling=spacing)<8200]=-1
    page=Image.new('RGB',(2080,1620),BG)
    label(page,32,16,'Stamp 106    /    Long valley corridors',46,True)
    label(page,32,84,'13 × 9 km    •    Original long valley windows from C-026    •    Identical lighting and scale',24)
    for j,name in enumerate(stats):
        label(page,32+j*1025,132,name,32,True,ACC if j else INK)
    sites=[]
    for i in range(2):
        y,x=g['read'](g['E']/'mt25/build_r2/out/LONG.json')['centres'][i]
        assert score[y,x]>=0
        sites.append([int(y),int(x)])
        for j,z in enumerate((parent,candidate)):
            a=z[y-ry:y+ry,x-rx:x+rx]
            page.paste(Image.fromarray(shade(a,dy,dx)).resize((1000,692),Image.Resampling.BICUBIC),(32+j*1025,186+i*710))
        score[max(0,y-2*ry):y+2*ry,max(0,x-2*rx):x+2*rx]=-1
    # Inspection only. Centre a broader view on the largest through-flow
    # path in the original upstream window, retaining both sides.
    y,x=sites[0]
    flow=accumulate(np.full(parent.size,dx*dy),
        np.arange(parent.size)+np.where(interior,np.array([0,-w,w,-1,1,-w-1,-w+1,w-1,w+1])[before],0).ravel(),
        valid[np.argsort(-parent.ravel()[valid])]).reshape(parent.shape)
    band=flow[y-ry:y+ry,x-rx:x+rx]
    centre=x-rx+int(np.median(np.argmax(band,axis=1)))
    span=round(4550/dx)
    close=Image.new('RGB',(2112,2260),BG)
    label(close,34,22,'Stamp 106    /    Long valley walls',44,True)
    label(close,34,85,'Same 9.1 × 9 km reach    •    North up    •    Opposite lighting below',25)
    for j,(name,z) in enumerate(zip(stats,(parent,candidate))):
        left=34+1042*j
        label(close,left,135,name,32,True,ACC if j else INK)
        terrain=z[y-ry:y+ry,centre-span:centre+span]
        for k,light in enumerate((1,-1)):
            close.paste(Image.fromarray(shade(terrain,dy,dx,light)).resize((1010,1000),Image.Resampling.BICUBIC),(left,195+k*1020))
    close.save(g['out']/'FLANKS.png')
    close.resize((1056,1130)).save(g['out']/'flanks_small.png')
    stats['centres']=sites
    g['save']('LONG.json',stats)
    page.save(g['out']/'LONG.png')
    page.resize((1040,810)).save(g['out']/'long_small.png')
