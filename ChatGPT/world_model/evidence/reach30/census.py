"""Screen nonoverlapping 4 km main-stream blocks at matched sites."""
import numpy as np
from scipy.ndimage import gaussian_filter1d, map_coordinates, distance_transform_edt
from scipy.signal import find_peaks
from extra106 import accumulate

def samples(z,to,domain,fixed,step):
    w=z.shape[1]
    ids=np.flatnonzero(domain)
    flux=accumulate(np.full(z.size,np.prod(step)),to,ids[np.argsort(-z.ravel()[ids])])
    trunk=ids[flux[ids]>=12e6]
    # Follow largest donor upstream from each exit, assigning each edge once.
    donor={}
    for i in trunk[np.argsort(flux[trunk])]:
        donor[to[i]]=i
    ends=set(trunk)-set(donor.values()) # all edges have a receiver
    ends.update(i for i in trunk if donor[to[i]]!=i or not domain.flat[to[i]])
    pin=distance_transform_edt(~fixed,sampling=step)
    valid=distance_transform_edt(domain,sampling=step)
    for end in sorted(ends):
        line=[to[end],end]
        while line[-1] in donor:line.append(donor[line[-1]])
        pts=np.array(divmod(np.array(line),w)).T*step
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
        if s[-1]<4000:continue
        u=np.arange(0,s[-1],100.)
        axis=gaussian_filter1d(np.stack([np.interp(u,s,a) for a in pts.T]),2.5,axis=1,mode='nearest')
        dy,dx=np.gradient(gaussian_filter1d(axis,4,axis=1),axis=1)
        norm=np.array([-dx,dy])/np.maximum(1,np.hypot(dx,dy))
        for k in range(0,len(u)-39,40):
            centre=axis[:,k:k+40]/np.array(step)[:,None]
            if map_coordinates(valid,centre,order=1).min()<1800:continue
            for side in [-1,1]:
                xy=centre[:,:,None]+side*norm[:,k:k+40,None]*np.arange(0,1800,100)/np.array(step)[:,None,None]
                yield dict(end=int(end),km=int(k//10),length=round(s[-1]/1000,2),side=side,
                    pin_m=int(np.median(map_coordinates(pin,centre,order=1))),
                    y=int(centre[0,20]),x=int(centre[1,20])),xy

def measure(section):
    rise=section-section[:,:1]
    inner=rise[:,4:10].mean(1)
    outer=rise[:,12:].mean(1)
    def troughs(v,prom):
        return find_peaks(-gaussian_filter1d(v,1.25),prominence=prom,distance=5)[0]
    def short(p):
        a,b=troughs(inner,p),troughs(outer,p*.65)
        return sum(not np.any(abs(i-b)<=4) for i in a)
    return [round(float(np.median(inner)),1),len(troughs(inner,30)),short(30),short(20),short(40)]

def diagnose(g,z,active,domain,fixed,step,final=None):
    w=z.shape[1]
    to=np.arange(z.size)
    to[domain.ravel()]+=np.array([0,-w,w,-1,1,-w-1,-w+1,w-1,w+1])[g['diagnostic_codes'][domain]]
    records,coords=zip(*samples(z,to,domain,fixed,step))
    xy=np.stack(coords,axis=1)
    stamp=g['stamp']
    p=g['p'][stamp]
    loc=(p-p.min(0)+1)*g['z'].shape[1:]
    # Reconstruct the inherited upper-bound paths from C-020, independently
    # of the current drainage. Include all upstream perimeter inlets.
    inherited=(active&~domain)|fixed
    codes=np.zeros_like(z,dtype=int)
    for (i,j),b in zip(loc,g['codes'][stamp]):codes[i:i+b.shape[0],j:j+b.shape[1]]=b
    moves=np.array([0,-w,w,-1,1,-w-1,-w+1,w-1,w+1])
    u=np.flatnonzero(inherited)
    while u.size:
        v=u+moves[codes.ravel()[u]]
        u=v[domain.ravel()[v]&~inherited.ravel()[v]]
        inherited.ravel()[u]=True
    path_distance=distance_transform_edt(~inherited,sampling=step)
    for r,d in zip(records,map_coordinates(path_distance,xy[:,:,:,0],order=1)):
        r['path_m']=int(np.median(d))
    a=np.zeros_like(z)
    def read(name,tile):
        for (i,j),b in zip(loc,tile):a[i:i+b.shape[0],j:j+b.shape[1]]=b
        add(name,a)
    from show106 import shade,label,INK,ACC,BG
    from PIL import Image
    page=Image.new('RGB',(1800,1290),BG)
    names={'original':'Original','20raw':'C-020 before erosion','20':'C-020 after erosion and grading','21':'C-021','26':'C-026','28':'C-028'}
    dy,dx=step
    y,x=g['read'](g['E']/'mt25/build_r2/out/LONG.json')['centres'][0]
    ry,rx=round(4500/dy),round(6500/dx)
    ids=np.flatnonzero(domain)
    flux=accumulate(np.full(z.size,dx*dy),to,ids[np.argsort(-z.ravel()[ids])]).reshape(z.shape)
    c=x-rx+int(np.median(np.argmax(flux[y-ry:y+ry,x-rx:x+rx],axis=1)))
    span=round(4550/dx)
    def add(name,surface):
        if name in names and final is None:
            row,col=divmod(list(names).index(name),3)
            label(page,18+col*600,12+row*640,names[name],26,True,INK)
            image=Image.fromarray(shade(surface[y-ry:y+ry,c-span:c+span],dy,dx))
            page.paste(image.resize((570,566),Image.Resampling.LANCZOS),(16+600*col,60+640*row))
        for r,b in zip(records,map_coordinates(surface,xy,order=1)):r[name]=measure(b)
    if final is None:
        read('original',g['z'][stamp])
        for key,dirname in [('19','m912/build_r3'),('20','m13/build_r3'),('21','mt21/build_r3'),('23','mt23/build_r3'),('25','mt25/build_r2'),('29','upper29/build_r1')]:
            with np.load(g['E']/dirname/'out/SURFACE.npz') as f:
                np.testing.assert_array_equal(f['native'],p)
                if key in ('19','20'):read(key+'raw',f['structure'])
                read(key,f['height'])
    read('26',g['older'][stamp])
    add('28',z)
    if final is not None:add('30',final)
    g['save']('REACHES.json',records)
    summary={}
    for name,group in [('short',lambda r:r['length']<12),('long',lambda r:r['length']>=12),
                       ('bound',lambda r:r['path_m']<500),('unbound',lambda r:r['path_m']>=500),('pinned',lambda r:r['pin_m']<250),('free',lambda r:r['pin_m']>=250)]:
        rows=[r for r in records if r['28'][0]>=150 and group(r)]
        summary[name]=dict(n=len(rows),lines=len(set(r['end'] for r in rows)))
        for key in records[0]:
            if isinstance(records[0][key],list):
                summary[name][key]=[sum(int(r[key][j]>=2) for r in rows) for j in (1,2,3,4)]
    g['save']('SUMMARY.json',summary)

    if final is None:
        page.save(g['out']/'HISTORY.png')
        page.resize((900,645)).save(g['out']/'history_small.png')
        from world_model.evidence.m13.form106 import limit
        experiment=[]
        for km in (6,18,36):
            for bend in (0,250):
                v,u=np.indices((km*20+1,121))
                col=60+np.rint(bend/50*np.sin(2*np.pi*v[:,0]/60)).astype(int)
                for depth in (150,450,750):
                    original=2000.-v*1.
                    a=original.copy()
                    mask=np.ones_like(a,bool)
                    mask[[0,-1]]=False
                    mask[:,[0,-1]]=False
                    mask[np.arange(len(col)),col]=False
                    a[np.arange(len(col)),col]-=depth
                    limit(a.ravel(),mask.ravel(),121,50.,50.,np.zeros(a.size),np.full(a.size,3000.),np.full(a.size,.68))
                    # Fixed line 850 m from the mean axis, not a moving normal.
                    change=(original-a)[1:-1,77]
                    experiment.append(dict(km=km,bend=bend,depth=depth,max_lowering=float(change.max()),
                        lobes=len(find_peaks(change,prominence=30,distance=10)[0]),
                        width_m=float(np.median((original-a>30).sum(1)*50))))
        g['save']('LIMIT.json',experiment)

