"""Replay the C-020 initial uplift through its last pre-routing grade."""
import numpy as np
from scipy.ndimage import distance_transform_edt,zoom,gaussian_filter
from time import perf_counter
from world_model.evidence.m13.form106 import limit,erode
from world_model.production_research.uplift_valley import prepare_uplift,limit_uplift
def carve(g,modified):
    t=perf_counter()
    p,stamp,z,pins,core,ns,ew,codes,wet=[g[k] for k in ('p','stamp','z','pins','core','ns','ew','codes','wet')]
    h,w=z.shape[1:]
    dx=ew[core[0]]
    lo=p[stamp].min(0)-1
    shape=tuple((p[stamp].max(0)-lo+2)*[h,w])
    H,W=shape
    active=np.zeros(shape,bool)
    base=np.zeros(shape)
    fixed=np.zeros(shape,bool)
    code=np.zeros(shape,int)
    def box(k):
        y,x=(p[k]-lo)*[h,w]
        return np.s_[y:y+h,x:x+w]
    for k in np.flatnonzero(stamp):
        sl=box(k)
        base[sl]=z[k]
        fixed[sl]=pins[k]
        code[sl]=codes[k]
        active[sl]=True
    dist=distance_transform_edt(active,sampling=(ns,dx))
    domain=dist>250.
    seed=np.flatnonzero((dist<=250)&(dist>165))
    summit=tuple((p[core[0]]-lo)*[h,w]+core[1:])
    peak=z[core]
    # Retain upper bounds along inherited spill drainage paths and inlets.
    oldpaths=(active&~domain)|fixed
    u=np.flatnonzero(oldpaths)
    shifts=np.array([0,-W,W,-1,1,-W-1,-W+1,W-1,W+1])
    while len(u):
        v=u+shifts[code.ravel()[u]]
        u=v[domain.ravel()[v]&~oldpaths.ravel()[v]]
        oldpaths.ravel()[u]=True
    def smooth(x):
        a=np.clip(x,0,1)
        return a*a*(3.-2*a)
    rng=np.random.default_rng(1062026)
    def field(sx,sy):
        b=rng.normal(size=(max(4,int(H*ns/sy)),max(4,int(W*dx/sx))))
        return zoom(b,(H/b.shape[0],W/b.shape[1]),order=3)
    y,x=np.ogrid[:H,:W]
    rad=np.hypot((y-summit[0])*ns,(x-summit[1])*dx)
    fade=smooth((dist-250)/4700)*smooth((base-270)/850)
    # Long axis follows the authored bearing. Folded subsidiary divides
    # break up the former single rounded shoulder at several scales.
    from world_model.evidence.m13.spine import backbone,sheet
    X=(x-summit[1])*dx/1000
    Y=(summit[0]-y)*ns/1000
    mass=backbone(X,Y,peak,field,summit)
    prior=base.copy()
    for k in np.flatnonzero(stamp):prior[box(k)]=g['precursor'][k]
    blend=smooth((dist-250)/11500)
    fabric=base+blend*(mass-base)
    fabric[~domain]=base[~domain]
    panels=[('01    Original',base),('02    C-019',prior)]
    if g['job']=='shape':
        sheet(g,panels+[('03    Proposed divide',fabric)],dx,ns,'PLAN')
        g['save']('FRAME.json',dict(summit=list(map(int,summit)),shape=[int(H),int(W)],dx=dx,ns=ns))
        return
    # Equal-height controls influence their surroundings only as far as
    # needed for a continuous transition. The summit is unique.
    near,ix=distance_transform_edt(~fixed,sampling=(ns,dx),return_indices=True)
    # Let the inherited high spill lines carry their shoulders across the
    # fall line. The shape correction is long-wave, before small channels.
    strength_at_pins=gaussian_filter(np.exp(-(near/3800)**2),(28,32))
    freedom=np.clip(1-1.31*strength_at_pins,0,1)
    delta=fabric-base
    fabric=base+freedom*np.maximum(delta,-.21*near-65)
    fabric[~domain]=base[~domain]
    level=base[tuple(ix)]
    lower=np.maximum(250.,level-near*.72)
    upper=np.minimum(peak-1.,level+near*.66)
    upper[oldpaths]=np.minimum(upper[oldpaths],base[oldpaths])
    upper[fixed]=base[fixed]
    lower=np.minimum(lower,upper)
    lower[fixed]=base[fixed]

    rock=1.+.23*np.tanh(field(2700,5700))+.16*np.tanh(field(710,1400))+.12*np.tanh(field(205,380))+.14*np.tanh(field(64,75))
    strength=np.clip(.68*rock,.42,1.02)
    relief=np.zeros_like(base)
    for scale,amp in [(3100,139),(1340,86),(620,44),(295,23),(132,11),(61,4)]:
        f=field(scale,scale*1.27)
        relief+=amp*(.65-np.abs(f)+.38*f)
    raw=fabric+fade*smooth(rad/1600)*relief
    raw=np.minimum(raw,peak-1.-np.minimum(225,.041*rad))

    if modified:
        from world_model.production_research.bed_uplift import impose
        floorbase=base.copy()
        reference=base.copy()
        for k in np.flatnonzero(stamp):
            floorbase[box(k)]=g['prior'][k]
            reference[box(k)]=g['older'][k]
            code[box(k)]=g['pcodes'][k]
        to=np.arange(base.size).reshape(base.shape)
        to[domain]+=shifts[code[domain]]
        lower,upper,floor,active_wall,influence,adjusted,convergence=impose(
            raw,floorbase,reference,to,domain&~fixed,oldpaths,strength,(ns,dx),lower,upper)
        fade[floor]=0.
        base[floor]=floorbase[floor]
        fixed|=floor
        raw+=active_wall*.45*(reference-gaussian_filter(reference,(280/ns,280/dx)))
        # Uplift is resisted in concentrated tributaries during the
        # erosion cycles. Leave varying rock strength on the spurs.
        rock=rock*(1.-.26*influence*np.maximum(0.,convergence))
    else:
        influence=None
    raw[domain]=np.clip(raw[domain],lower[domain],upper[domain])
    raw[~domain]=base[~domain]
    def clamp(a):
        if modified:
            a[floor]=floorbase[floor]
            limit_uplift(a,domain,lower,upper,adjusted,influence,ns,dx)
            return
        limit(a.ravel(),domain.ravel(),W,dx,ns,lower.ravel(),upper.ravel(),strength.ravel())
    clamp(raw)
    body=raw.copy()
    formed=perf_counter()
    for step in range(16):
        # Uplift away from the base and repeated upstream incision.
        body+=fade*(12*rock*smooth(rad/1400)+(.036*(raw-body)))
        body[~domain]=base[~domain]
        body[fixed]=base[fixed]
        area=erode(body.ravel(),domain.ravel(),seed,W,dx,ns,rock.ravel(),fade.ravel(),.132,.036)
        clamp(body)
    # Keep the broad divide from the pre-incision design. Vary the
    # direction of local channel bends below the scale of the main spurs.
    from scipy.ndimage import map_coordinates
    sy=field(1100,1400)*104+field(400,380)*31
    sx=field(1400,1100)*114+field(385,430)*34
    factor=fade*smooth(near/850)
    warp=map_coordinates(body,[y+sy*factor/ns,x+sx*factor/dx],order=1,mode='nearest')
    body=warp+.17*gaussian_filter(fabric-warp,(23,27))*factor
    # Preserve the resolved C-019 microrelief nearest the fixed lines.
    fraction=smooth((near-260)/1650)
    body=prior+fraction*(body-prior)

    # Regenerate tributaries across the joins. Recondition only the places
    # with missing grade, retaining the earlier incision on the steeper faces.
    clamp(body)
    saved=body.copy()
    for step in range(6):
        body+=fade*(7*rock*smooth(rad/1250)+.035*(saved-body))
        body[~domain]=base[~domain]
        body[fixed]=base[fixed]
        erode(body.ravel(),domain.ravel(),seed,W,dx,ns,rock.ravel(),fade.ravel(),.076,.065)
        clamp(body)
    # Smooth transitions in rock while keeping the measured controls exact.
    body=gaussian_filter(body,.91)
    body=base+smooth((dist-250)/2300)*(body-base)
    body[fixed]=base[fixed]
    body[~domain]=base[~domain]
    clamp(body)

    assert np.all(body[floor]==floorbase[floor])
    return (np.stack([a[box(k)] for k in np.flatnonzero(stamp)]) for a in
            (raw,body,active_wall,floor))



def run(g):
    from world_model.production_research.bed_uplift import replace_structure
    p,stamp=g['p'],g['stamp']
    src=g['checked'](g['E']/'m912/build_r3/out/SURFACE.npz','625972f60470256e703d9d758bca38d3afc8a3e2738a37b94a3b9305bc72e690')
    with np.load(src) as f:
        np.testing.assert_array_equal(p[stamp],f['native'])
        g['precursor']=g['z'].copy()
        g['precursor'][stamp]=f['height']
    control=g['read'](g['D']/'carve_r1/out/REPLAY.json')
    assert control['initial_control_exact'] and control['final_control_exact']
    x,y,influence,floor=carve(g,True)
    np.testing.assert_array_equal(y[floor],g['prior'][stamp][floor])
    pins=g['pins'][stamp]
    np.testing.assert_array_equal(y[pins],g['z'][stamp][pins])
    delta=y-g['older'][stamp]
    np.savez_compressed(g['out']/'CHANGE.npz',delta=delta,influence=influence,native=p[stamp])
    g['save']('REPLAY.json',dict(control=control,source=g['digest'](g['module']),
        adapter=g['digest'](g['D']/'bed_replay.py'),bed=g['digest'](g['module'].with_name('bed_uplift.py')),
        floor_count=int(floor.sum()),max_delta=float(abs(delta).max()),controls=int(pins.sum()),
        change_sha=g['digest'](g['out']/'CHANGE.npz')))
