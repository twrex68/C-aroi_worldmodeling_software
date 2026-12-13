"""Read the exported arrays without importing the constructor or Landlab."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

def verify(src,keys,lookup,p,peak,locked,pos,d,ns,ew,widths,surface,D,save,digest,read):
    base,raw,z=[d[k] for k in ('retained','proposed','final')]
    H,W=z.shape
    with np.load(src) as f:
        ref=f['height']
        codes=f['codes']
        wet=f['wet']
        signed=np.flatnonzero(f['signed'])
        assert f['source_stamp'][keys].all() and not wet[keys].any()
    h,w=ref.shape[1:]
    def pack(field):
        return field[keys].transpose(0,2,1,3).reshape(H,W)
    np.testing.assert_array_equal(pack(ref),base)
    np.testing.assert_array_equal(pack(codes),d['codes'])
    np.testing.assert_array_equal(locked,d['locked'])
    np.testing.assert_array_equal(widths,d['widths'])
    moves=np.array([(0,0),(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)])
    def steepest(a):
        best=np.zeros((H-2,W-2))
        code=np.zeros_like(best,dtype=int)
        for k,(dy,dx) in enumerate(moves[1:],1):
            run=np.hypot(dy*ns,dx*(widths[1:-1]+widths[1+dy:H-1+dy])*.5)
            slope=(a[1:-1,1:-1]-a[1+dy:H-1+dy,1+dx:W-1+dx])/run[:,None]
            mask=slope>best
            code[mask]=k
            best[mask]=slope[mask]
        return int((code!=d['codes'][1:-1,1:-1]).sum()),int((code==0).sum())
    checks={}
    checks['source_replayed']=read(D/'replay_r1/out/REPLAY.json')['exact']
    checks['full_window']=bool(min((H-1)*ns,(W-1)*min(widths))>=30000 and np.isfinite(z).all())
    checks['protected']=bool(np.array_equal(base[locked],z[locked]) and z[peak]==base.max()==z.max() and (z>0).all() and (z<=base).all())
    Y,X=np.indices(z.shape)
    dy,dx=moves[d['codes']].transpose(2,0,1)
    edge=(Y==0)|(Y==H-1)|(X==0)|(X==W-1)
    to=np.where(edge,Y*W+X,(Y+dy)*W+X+dx)
    np.testing.assert_array_equal(to,d['receivers'])
    # Area must equal each cell's area plus its immediate inflows.
    area=d['area']
    acc=np.bincount(to[~edge],weights=area[~edge],minlength=z.size).reshape(z.shape)+ns*widths[:,None]
    np.testing.assert_allclose(acc,area,rtol=1e-10)
    alpha=.01*np.sqrt(area)/np.hypot(dy*ns,dx*ew)
    residual=base-raw-alpha*(raw-raw.ravel()[to])
    err=float(np.max(abs(residual[~locked])))
    checks['implicit_step']=err<1e-6
    ref[keys]=z.reshape(keys.shape[0],h,keys.shape[1],w).transpose(0,2,1,3)
    def trace(start):
        k,r,c=map(int,start)
        steps=0
        while not wet[k,r,c]:
            a,b=moves[codes[k,r,c]]
            dr,i=divmod(r+a,h)
            dc,j=divmod(c+b,w)
            t=lookup[tuple(p[k]+[dr,dc])]
            assert ref[k,r,c]>ref[t,i,j]
            k,r,c=t,i,j
            steps+=1
        return [*map(int,p[k]),int(r),int(c),float(ref[k,r,c]),steps]
    routes=[trace((keys[peak[0]//h,peak[1]//w],peak[0]%h,peak[1]%w)),trace((signed[len(signed)//2],h//2,w//2))]
    checks['marine_witnesses']=routes==[[2032,1417,15,14,0.,43373],[2032,1417,15,14,0.,35379]]
    report={}
    for name,a in [('parent',base),('unconstrained',raw),('candidate',z)]:
        changes,pits=steepest(a)
        drop=a-a.ravel()[to]
        local=gaussian_filter(a,(250/ns,250/ew))-a
        trunk=(area>=1e6)&~locked
        slope=np.hypot(*np.gradient(a,ns,ew))
        report[name]=dict(receiver_changes=changes,pits=pits,wetless_minimum_drop_m=float(drop[~edge].min()),
            incision_m=float(np.median(local[trunk])),steep_p99_deg=float(np.degrees(np.arctan(np.percentile(slope,99)))),
            cells_lowered_1m=int((base-a>1).sum()),max_cut_m=float((base-a).max()),cut_volume_m3=float(((base-a)*ns*widths[:,None]).sum()))
        # Score steep neighbours within 250 m of the archived spill lines.
        from scipy.ndimage import distance_transform_edt
        away=np.ones_like(z,dtype=bool)
        away[tuple(pos.T)]=False
        near=distance_transform_edt(away,sampling=(ns,ew))<=250
        step=np.maximum(abs(a-np.roll(a,1,0))/ns,abs(a-np.roll(a,1,1))/ew)
        near[:1]=False
        near[:,:1]=False
        report[name]['spill_edges']=int(near.sum())
        report[name]['spill_p99_deg']=float(np.degrees(np.arctan(np.percentile(step[near],99))))
        report[name]['spill_over45']=int((near&(step>1)).sum())
    checks['routes']=all(report[k]['receiver_changes']==0 and report[k]['wetless_minimum_drop_m']>0 for k in ('parent','candidate'))
    report.update(witnesses=routes,spill_pins=len(pos),fixed=int(locked.sum()),residual_m=err,
        cells=z.size,above_mm=int((base-z>.001).sum()),changed=int((base!=z).sum()),
        pitch=[ns,ew],area_km2=float(widths.sum()*ns*W/1e6))
    save('AUDIT.json',report)
    folder=D/'plate_r1/out'
    claim=folder/'CLAIMS.json'
    claims=read(claim)
    checks['plate']=digest(folder/'COMPARISON.png')==claims['plate_sha256']
    supported=all(report[side][q['measure']]==q[side] for q in claims['expect_measured'] for side in ('parent','candidate'))
    summary='Exact summit, spill pins, drainage directions and both ocean routes hold.' if all(checks.values()) else str([k for k in checks if not checks[k]])
    save('VERIFY.json',dict(candidate='C-017',surface_sha256=digest(surface),claims_sha256=digest(claim),checks=checks,
         passed=all(checks.values()),claims_supported=supported,summary=summary,measures=report,tokens=0))

