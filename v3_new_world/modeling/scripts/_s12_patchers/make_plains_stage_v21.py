"""Verify the entire stored feature map, including its boundary.

REUSE CHECK: Stage F v20 already checks local mapped quadrilaterals but leaves
global overlap unresolved. Extend that exact adapter with a sampled-grid mesh
check; do not replace the approved warp or introduce a second terrain model.
Source support v19 supplies complete upstream features, not a mapping proof.
The code/catalog search found no existing mesh-boundary overlap validator.
See modeling/derivations/earth_feature_adaptation_v1.md.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v20.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='a851321922b9f98ef103d0bdc60ecdc2183b610ee123cde0926b2e9d1bc84252'
addition=r'''


def verify_sampled_feature_map(target_xy_m, source_xy_m):
    """Check the complete stored rectangular grid as a triangular disk.

    Every cell has the same diagonal (upper-left to lower-right). Strictly
    consistent triangle orientation and a simple boundary give winding degree
    one: no interior point can have multiple positive preimages. This is a
    property of the STORED piecewise-linear map, not of an unsampled TPS.
    It does not certify hydrology, feature coverage, novelty or morphology.
    """
    from fractions import Fraction
    target=np.asarray(target_xy_m,dtype=np.float64);source=np.asarray(source_xy_m,dtype=np.float64)
    if target.shape!=source.shape or target.ndim!=3 or target.shape[2]!=2 or min(target.shape[:2])<3:
        raise ValueError('Sampled-map registration')
    if not np.isfinite(target).all() or not np.isfinite(source).all():
        raise ValueError('Nonfinite sampled map')
    def orientation(a,b,c):
        # Fast sign with a conservative absolute-coordinate roundoff bound;
        # ambiguous signs use exact rational representations of stored floats.
        value=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        bound=64*np.finfo(float).eps*max(1.,float(np.max(abs(np.array([a,b,c])))))**2
        if abs(value)>bound:return 1 if value>0 else -1
        ax,ay=map(Fraction,map(float,a));bx,by=map(Fraction,map(float,b));cx,cy=map(Fraction,map(float,c))
        v=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
        return 1 if v>0 else (-1 if v<0 else 0)
    def signs(a,b,c):
        v=(b[...,0]-a[...,0])*(c[...,1]-a[...,1])-(b[...,1]-a[...,1])*(c[...,0]-a[...,0])
        bound=64*np.finfo(float).eps*max(1.,float(np.max(abs(a))),float(np.max(abs(b))),float(np.max(abs(c))))**2
        sign=np.sign(v).astype(np.int8)
        for y,x in np.argwhere(abs(v)<=bound):sign[y,x]=orientation(a[y,x],b[y,x],c[y,x])
        return sign
    def on_segment(p,a,b):
        return orientation(a,b,p)==0 and bool(np.all(p>=np.minimum(a,b)) and np.all(p<=np.maximum(a,b)))
    def inspect(xy):
        a=xy[:-1,:-1];b=xy[:-1,1:];c=xy[1:,1:];d=xy[1:,:-1]
        s1=signs(a,b,c);s2=signs(a,c,d);sign=int(s1[0,0])
        if sign==0 or np.any(s1!=sign) or np.any(s2!=sign):raise ValueError('Folded/degenerate sampled triangles')
        ring=np.concatenate((xy[0],xy[1:,-1],xy[-1,-2::-1],xy[-2:0:-1,0]))
        if len(np.unique(ring,axis=0))!=len(ring):raise ValueError('Repeated sampled boundary vertex')
        ends=np.roll(ring,-1,axis=0);lo=np.minimum(ring,ends);hi=np.maximum(ring,ends);n=len(ring);tested=0
        for i in range(n):
            # Adjacent collinear backtracking also overlaps the boundary.
            prev=ring[(i-1)%n];cur=ring[i];nxt=ring[(i+1)%n]
            if on_segment(nxt,prev,cur) or on_segment(prev,cur,nxt):raise ValueError('Backtracking boundary')
            candidates=np.flatnonzero(np.all(hi>=lo[i],axis=1)&np.all(lo<=hi[i],axis=1))
            for j in candidates:
                if j<=i+1 or (i==0 and j==n-1):continue
                tested+=1;a,b=ring[i],ends[i];c,d=ring[j],ends[j]
                s=(orientation(a,b,c),orientation(a,b,d),orientation(c,d,a),orientation(c,d,b))
                if s[0]*s[1]<0 and s[2]*s[3]<0:raise ValueError('Self-crossing sampled boundary')
                if on_segment(c,a,b) or on_segment(d,a,b) or on_segment(a,c,d) or on_segment(b,c,d):
                    raise ValueError('Touching/overlapping sampled boundary')
        return sign,dict(triangles=int(2*s1.size),boundary_vertices=n,nonadjacent_boundary_pairs_tested=tested)
    ts,tr=inspect(target);ss,sr=inspect(source)
    if ts!=ss:raise ValueError('Reflected sampled map')
    return dict(status='STORED_GRID_MESH_EMBEDDING_CHECK_PASS',target=tr,source=sr,
        interpolation='upper-left/lower-right diagonal, linear within each stored triangle',
        exclusions=['unsampled continuous TPS','drainage continuity','feature coverage','naturalness','novelty'])
'''
body=raw.decode('utf-8')
old='source_reference_yx=None):';new='source_reference_yx=None, verify_mesh=False):'
assert body.count(old)==1;body=body.replace(old,new)
old='    return result,mapped,report\n'
new="""    if verify_mesh:
        report['sampled_map_embedding']=verify_sampled_feature_map(xy,mapped)
        report['limitations'].append('Use the checked stored triangular map for feature transport; no continuous TPS injectivity is inferred.')
    return result,mapped,report
"""
assert body.count(old)==1;body=body.replace(old,new)
body='# REUSE CHECK v21: v20 warp plus whole sampled-map validation; see make_plains_stage_v21.py.\n'+body+addition
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k!='adapt_earth_feature')
# Module main must stay after the optional helper definition for command use.
tail='if __name__ == "__main__":\n    main()'
if tail in body:body=body.replace(tail,'')+'\n'+tail+'\n'
p=here/'l3_plains_stage_v21.py';data=body.encode('utf-8')
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
