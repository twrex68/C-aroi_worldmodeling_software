"""Cell-footprint sampling through the existing stored feature map.
REUSE CHECK: F v33/v25 supplies the checked PL map and source transport;
anchor v8 supplies average-warp diagnostic views, not nonaffine-map integration.
Extend the same producer with exact bilinear-source area integration. All parent
functions remain AST-identical. No new terrain runner, noise or erosion model.
"""
import ast, hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1]
raw=(here/'l3_plains_stage_v33.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='e20b389b3dd9d9ec9dd101f50358ce6f0627dce144f655c12bd0766b3ea28581'
addition=r'''


from numba import njit as _earth_njit


@_earth_njit(cache=False)
def _earth_clip_polygon(points, count, axis, bound, above):
    result=np.empty((12,2),np.float64);n=0
    if count==0:return result,n
    previous=points[count-1];pin=(previous[axis]>=bound) if above else (previous[axis]<=bound)
    for k in range(count):
        current=points[k];cin=(current[axis]>=bound) if above else (current[axis]<=bound)
        if cin!=pin:
            t=(bound-previous[axis])/(current[axis]-previous[axis])
            result[n]=previous+t*(current-previous);n+=1
        if cin:result[n]=current;n+=1
        previous=current;pin=cin
    return result,n


@_earth_njit(cache=False)
def _earth_triangle_mean(z,eligible,triangle,max_cells):
    """Exact integral of piecewise bilinear z over one affine mapped triangle."""
    area=abs((triangle[1,0]-triangle[0,0])*(triangle[2,1]-triangle[0,1])-
             (triangle[1,1]-triangle[0,1])*(triangle[2,0]-triangle[0,0]))*.5
    if area<=0:raise ValueError('Degenerate source triangle')
    x0=int(np.floor(triangle[:,0].min()));x1=int(np.floor(triangle[:,0].max()))
    y0=int(np.floor(triangle[:,1].min()));y1=int(np.floor(triangle[:,1].max()))
    if (x1-x0+1)*(y1-y0+1)>max_cells:raise ValueError('Sampling resource cell bound exceeded')
    total=0.;covered=0.
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            p,n=_earth_clip_polygon(triangle,3,0,float(x),True)
            p,n=_earth_clip_polygon(p,n,0,float(x+1),False)
            p,n=_earth_clip_polygon(p,n,1,float(y),True)
            p,n=_earth_clip_polygon(p,n,1,float(y+1),False)
            for k in range(1,n-1):
                a=p[0];b=p[k];c=p[k+1]
                piece=abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))*.5
                if piece==0:continue
                if y<0 or x<0 or y+1>=z.shape[0] or x+1>=z.shape[1]:
                    raise ValueError('Cell footprint exceeds acquired source support')
                if not (eligible[y,x] and eligible[y+1,x] and eligible[y,x+1] and eligible[y+1,x+1]):
                    raise ValueError('Cell footprint touches unapproved source sample')
                value=0.
                # Three symmetric barycentric points integrate degree two
                # exactly. Bilinear source height composed with an affine map
                # is quadratic; clipping splits every source interpolation cell.
                for vertex in range(3):
                    q=(a+b+c)/6.+(a if vertex==0 else (b if vertex==1 else c))*.5
                    u=q[0]-x;v=q[1]-y
                    value+=(1-v)*((1-u)*z[y,x]+u*z[y,x+1])+v*((1-u)*z[y+1,x]+u*z[y+1,x+1])
                total+=piece*value/3.;covered+=piece
    if abs(covered-area)>1e-9*max(1.,area):raise ValueError('Incomplete source integration area')
    return total/area


@_earth_njit(cache=False)
def _earth_cell_mean_kernel(z,eligible,target,mapped,max_cells):
    h,w=target.shape[:2];result=np.empty((h-2,w-2));minimum_area=np.inf;maximum_area=0.
    # Eight rays around each pixel centre. Corner values are evaluated in the
    # SAME UL->LR PL triangulation used by transport_earth_features, not a new
    # continuous TPS or bilinear deformation.
    for y in range(1,h-1):
        for x in range(1,w-1):
            rings=np.empty((2,8,2))
            for which in range(2):
                v=target if which==0 else mapped
                rings[which,0]=(v[y-1,x-1]+v[y,x])*.5
                rings[which,1]=(v[y-1,x]+v[y,x])*.5
                rings[which,2]=(v[y-1,x]+v[y,x+1])*.5
                rings[which,3]=(v[y,x+1]+v[y,x])*.5
                rings[which,4]=(v[y+1,x+1]+v[y,x])*.5
                rings[which,5]=(v[y+1,x]+v[y,x])*.5
                rings[which,6]=(v[y,x-1]+v[y+1,x])*.5
                rings[which,7]=(v[y,x-1]+v[y,x])*.5
            integral=0.;area=0.
            for k in range(8):
                a=rings[0,k]-target[y,x];b=rings[0,(k+1)%8]-target[y,x]
                weight=abs(a[0]*b[1]-a[1]*b[0])*.5
                tri=np.empty((3,2));tri[0]=mapped[y,x];tri[1]=rings[1,k];tri[2]=rings[1,(k+1)%8]
                integral+=weight*_earth_triangle_mean(z,eligible,tri,max_cells);area+=weight
            if area<=0:raise ValueError('Degenerate target cell footprint')
            result[y-1,x-1]=integral/area
            minimum_area=min(minimum_area,area);maximum_area=max(maximum_area,area)
    return result,minimum_area,maximum_area


def sample_earth_cell_means(source_m,source_step_m,eligible,target_xy_m,mapped_source_xy_m,*,max_source_cells_per_triangle=4096):
    """Cell means on the interior of a checked map with a one-sample collar.

    ALL terrain families start/stop with 6-12 qualified fine GIS/scientific-image
    examples per subclass. This sampling operation neither qualifies a bank nor
    certifies naturalness, changed drainage, novelty or terrain fidelity.
    Source map coordinates follow adapt_earth_feature: metres from sample [0,0],
    east positive and north positive. Source heights are bilinearly reconstructed.
    The area mean is a footprint low-pass, NOT an ideal bandlimited reconstruction.
    """
    z=np.asarray(source_m,dtype=np.float64);mask=np.asarray(eligible)
    target=np.asarray(target_xy_m,dtype=np.float64);mapped=np.asarray(mapped_source_xy_m,dtype=np.float64)
    if z.ndim!=2 or min(z.shape)<2 or mask.shape!=z.shape or mask.dtype.kind!='b' or not np.isfinite(z).all():
        raise ValueError('Invalid source heights/eligibility')
    if not np.isfinite(source_step_m) or source_step_m<=0 or type(max_source_cells_per_triangle) is not int or max_source_cells_per_triangle<1:
        raise ValueError('Invalid physical sampling/resource bound')
    if target.ndim!=3 or target.shape[-1]!=2 or mapped.shape!=target.shape or min(target.shape[:2])<3:
        raise ValueError('A complete one-sample target map collar is required')
    if not np.isfinite(target).all() or not np.isfinite(mapped).all():raise ValueError('Nonfinite map')
    embedding=verify_sampled_feature_map(target,mapped)
    source_index=mapped/np.array([source_step_m,-source_step_m])
    values,amin,amax=_earth_cell_mean_kernel(z,mask,target,source_index,max_source_cells_per_triangle)
    if not np.isfinite(values).all():raise ValueError('Nonfinite cell means')
    return values,dict(status='FOOTPRINT_SAMPLING_NOT_TERRAIN_ACCEPTANCE',
        method='exact piecewise-bilinear source integral through checked UL-to-LR PL map',
        source_step_m=float(source_step_m),retained_map_slice=[1,-1,1,-1],
        target_cell_area_m2_min_max=[float(amin),float(amax)],embedding=embedding,
        limitations=['Cell-area low-pass is not a perfect Nyquist filter.',
                    'New source/target drainage must be checked on retained cell means.',
                    'Source naturalness and effective native accuracy are separate gates.'])
'''
body=raw.decode('utf-8')+addition
old={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
new={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(new[k]==v for k,v in old.items())
data=('# REUSE CHECK v34: cell means through existing checked PL map; see patcher.\n'+body).encode()
p=here/'l3_plains_stage_v34.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
