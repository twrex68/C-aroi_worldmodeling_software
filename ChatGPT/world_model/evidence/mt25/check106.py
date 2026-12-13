"""Independent physical verification. Does not import the constructor."""
import numpy as np
from numba import njit
from scipy.ndimage import minimum_filter,maximum_filter

@njit
def graph(z,wet,codes,neighbors,steps,dy,ew):
    N,H,W=z.shape
    terminals=np.full(z.size,-1,np.int32)
    low=1.e10
    largest=0.
    receiver=np.empty(z.size,np.int32)
    for k in range(N):
        for r in range(H):
            for c in range(W):
                i=(k*H+r)*W+c
                a,b=steps[codes[k,r,c]]
                if wet[k,r,c]:
                    assert codes[k,r,c]==0 and z[k,r,c]==0
                    terminals[i]=receiver[i]=i
                    continue
                y=r+a
                x=c+b
                j=neighbors[k,y//H+1,x//W+1]
                assert j>=0 and neighbors[k,y//H+1,1]>=0 and neighbors[k,1,x//W+1]>=0
                delta=z[k,r,c]-z[j,y%H,x%W]
                assert delta>0 and z[k,r,c]>0
                low=min(low,delta)
                largest=max(largest,delta/np.hypot(a*dy,b*(ew[k]+ew[j])/2))
                receiver[i]=(j*H+y%H)*W+x%W
    for i in range(z.size):
        j=i
        while terminals[j]<0:j=receiver[j]
        term=terminals[j]
        j=i
        while terminals[j]<0:
            terminals[j]=term
            j=receiver[j]
    return terminals,low,largest

def measures(a,ns,ew):
    s=np.degrees(np.arctan(np.hypot(*np.gradient(a,ns,ew))))
    return dict(slope_p90_deg=float(np.percentile(s,90)),slope_p50_deg=float(np.median(s)),
        high_slope_p50_deg=float(np.median(s[a>=np.percentile(a,65)])),
        relief_m=[float(np.median(maximum_filter(a,n)-minimum_filter(a,n))) for n in (21,109,217)],
        gentle_pct=float(np.mean(s<3)*100),max_slope_deg=float(s.max()),summit_cap_km2=float((a>a.max()-100).sum()*ns*ew/1e6))

def check(g,src,version):
    z,st,p,wet,code,core,D=g['z'],g['stamp'],g['p'],g['wet'],g['codes'],g['core'],g['D']
    ns,ew=g['ns'],g['ew']
    lookup=g['lookup']
    def crop(a):
        k=np.array([[lookup[y,x] for x in range(2417,2452)] for y in range(1564,1581)])
        return a[k].transpose(0,2,1,3).reshape(765,875)
    final=z.copy()
    dest=code.copy()
    with np.load(src) as f:
        assert f['parent_sha256'].item()==g['digest'](g['src'])
        np.testing.assert_array_equal(p[st],f['native'])
        np.testing.assert_array_equal(z[st],f['prior'])
        final[st]=f['height']
        dest[st]=f['codes']
        dest[~st]=f['outside_directions']
        lift=final[st]-f['before']
    ij=np.unravel_index(lift.argmax(),lift.shape)
    idx=np.flatnonzero(st)[ij[0]]
    neighbors=np.array([[[lookup.get((r+i,c+j),-1) for j in (-1,0,1)] for i in (-1,0,1)] for r,c in p],int)
    original,_,_=graph(z,wet,code,neighbors,g['moves'],ns,ew)
    ends,low,high=graph(final,wet,dest,neighbors,g['moves'],ns,ew)
    t=ends.reshape(z.shape)
    routes=[]
    for path in g['traces']:
        old=tuple(path[-1])
        k,i,j=np.unravel_index(t[tuple(path[0])],z.shape)
        routes.append(dict(terminal=[*map(int,p[k]),int(i),int(j)],same=bool((k,i,j)==old)))
    checks=dict(peak=bool(final[core]==z[core]==final.max() and (final==final.max()).sum()==1),
        geographic=np.array_equal(final[~st],z[~st]),spill=np.array_equal(final[g['pins']],z[g['pins']]),
        stages=np.array_equal(final[wet],z[wet]),descending=bool(low>0),marine=all(r['same'] for r in routes),
        all_destinations=np.array_equal(original,ends))
    evals=dict(parent=measures(crop(g["prior"]),ns,ew[core[0]]),candidate=measures(crop(final),ns,ew[core[0]]))
    evals['original']=measures(crop(z),ns,ew[core[0]])
    evals.update(routes=routes,lift_max_m=float(lift.max()),lift_location=[*map(int,p[idx]),int(ij[1]),int(ij[2])],
        above25=int((lift>25).sum()),over1=int((lift>1).sum()),changed=int((final!=z).sum()),rerouted=int((code!=dest).sum()),
        other_ends=int((original!=ends).sum()),min_step_m=float(low),max_receiver_angle_deg=float(np.degrees(np.arctan(high))),
        dry=int((~wet).sum()),fixed=int(g['pins'].sum()),stamp=int(z[st].size))
    from bends import bends
    bends(g,crop,final,dest)
    from local import examine
    examine(g,crop,final)
    g['save']('AUDIT.json',dict(checks=checks,metrics=evals))
    if g['job']=='inspect':return
    plate=D/('build_'+version)/'out'
    claims=plate/'CLAIMS.json'
    doc=g['read'](claims)
    checks['plate']=doc['plate_sha256']==g['digest'](plate/'COMPARISON.png')
    supported=all(evals[side][item['measure']]==item[side] for side in ['parent','candidate'] for item in doc['expect_measured'])
    summary='Summit, spill heights, perimeter and every downstream marine destination preserved.' if all(checks.values()) else str([k for k,v in checks.items() if not v])
    g['save']('VERIFY.json',dict(candidate='C-025',surface_sha256=g['digest'](src),claims_sha256=g['digest'](claims),
        passed=all(checks.values()),claims_supported=supported,summary=summary,checks=checks,measures=evals,tokens=0))









