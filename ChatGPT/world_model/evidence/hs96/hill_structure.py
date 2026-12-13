"""Explicit unequal hollow network and hill-to-plain geometry, analytical only.

No raw Earth heights, global incision, or final additive noise. Dimensions
are provisional engineering hypotheses, not a new LP height assignment.
"""
import numpy as np
from scipy.spatial import cKDTree


def bezier(control,t):
    t=np.asarray(t)[:,None]
    return ((1-t)**3*control[0]+3*(1-t)**2*t*control[1]+
            3*(1-t)*t*t*control[2]+t**3*control[3])


def upper(x,y):
    regional=640.+.0018*y-.0015*x
    edge=1000.+900.*np.sin(y/7300.)
    u=np.clip((edge-x+3500.)/8000.,0.,1.)
    u=u*u*(3.-2.*u)
    # A few continuous regional interfluves of unequal length and orientation,
    # not the field of fine waves that organized the failed erosion probes.
    field=np.zeros_like(x,dtype=float)
    rng=np.random.default_rng(819)
    for _ in range(72):
        cx=rng.uniform(-30000.,3000.);cy=rng.uniform(-24000.,24000.)
        short=rng.uniform(650.,2200.);long=rng.uniform(1900.,4900.)
        angle=rng.uniform(-1.4,1.4);amplitude=rng.normal(0.,.7)
        along=(x-cx)*np.cos(angle)+(y-cy)*np.sin(angle)
        across=-(x-cx)*np.sin(angle)+(y-cy)*np.cos(angle)
        field+=amplitude*np.exp(-.5*((along/long)**2+(across/short)**2))
    relief=92.+68.*np.tanh(field*.7)
    return regional+u*relief,regional,u


def network(seed=53):
    rng=np.random.default_rng(seed)
    curves=[]
    main=np.array([[18000.,-2500.],[7000.,-6500.],[-3300.,-400.],[-18500.,3600.]])
    bed0=float(upper(*main[0])[1])-3.
    bed1=float(upper(*main[-1])[0])-8.
    def add(control,down,up,rank,parent=None,junction=None):
        length=float(np.linalg.norm(np.diff(bezier(control,np.linspace(0,1,101)),axis=0),axis=1).sum())
        t=np.linspace(0.,1.,int(np.ceil(length/20.))+1)
        xy=bezier(control,t)
        # Smooth monotone grade, with more headwater rise near the hollow tip.
        stage=down+(up-down)*(.58*t+.42*t*t)
        curves.append(dict(xy=xy,bed=stage,rank=rank,control=control,length=length,
                           parent=parent,junction=junction,down=down,up=up))
        return len(curves)-1
    add(main,bed0,bed1,0)
    for index,(t,side) in enumerate(((.22,1),(.37,-1),(.49,1),(.62,-1),(.73,1),(.86,-1),(.94,1))):
        start=bezier(main,np.array([t]))[0]
        startstage=bed0+(bed1-bed0)*(.58*t+.42*t*t)
        end=start+np.array([-rng.uniform(1300.,3600.),side*rng.uniform(3800.,8700.)])
        control=np.array([start,start+[-1300.,side*350.],end+[900.,-side*1600.],end])
        endstage=max(startstage+12.,float(upper(*end)[0])-4.)
        branch=add(control,startstage,endstage,1,0,float(t))
        # Unequal, sparse heads. They are attached to physical tributaries,
        # not initiated at every surface cell.
        for k in range(1 if index%3==0 else 2):
            s=float(rng.uniform(.50,.85))
            anchor=bezier(control,np.array([s]))[0]
            anchorstage=startstage+(endstage-startstage)*(.58*s+.42*s*s)
            branchside=side if k==0 else -side
            endpoint=anchor+[-rng.uniform(900.,2300.),branchside*rng.uniform(900.,2200.)]
            child=np.array([anchor,anchor+[-450.,side*200.],endpoint+[500.,-branchside*300.],endpoint])
            tip=max(anchorstage+5.,float(upper(*endpoint)[0])-2.)
            add(child,anchorstage,tip,2,branch,s)
    return curves


def surface(x,y,seed=53,*,detail=True):
    cap,regional,u=upper(x,y)
    height=cap.copy()
    curves=network(seed)
    trees=[cKDTree(c['xy']) for c in curves]
    values=np.column_stack((x.ravel(),y.ravel()))
    out=height.ravel()
    for offset in range(0,len(values),12000):
        points=values[offset:offset+12000]
        target=np.full(len(points),np.inf)
        # Compare the envelope of every influencing branch. A global nearest
        # handful can omit a slightly farther, lower trunk and leave a jump.
        for curve,tree in zip(curves,trees):
            d,idx=tree.query(points,k=min(32,len(curve['xy'])))
            rank=curve['rank']
            scale=[720.,490.,270.][rank]
            floor_width=[95.,45.,14.][rank]
            bank_distance=np.maximum(d-floor_width,0.)
            profile=curve['bed'][idx]+72.*(bank_distance/scale)**1.65
            target=np.minimum(target,profile.min(axis=1))
        out[offset:offset+len(points)]=np.minimum(out[offset:offset+len(points)],target)
    height=out.reshape(x.shape)
    # Exact output has no shader-generated geometry. The process detail flag
    # is held until complete fine-role comparisons support an actual operator.
    return dict(height=height,initial=cap,regional=regional,curves=curves,
                detail_operator_applied=False)
