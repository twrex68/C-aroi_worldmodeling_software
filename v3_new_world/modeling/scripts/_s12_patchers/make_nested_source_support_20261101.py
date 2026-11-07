"""REUSE CHECK: extend source-support v19, geometry v3 and E4/route-v3.
The approved capacity diagnostic already proves a nested raw closure; move that
operation into the existing parameterized support producer. Keep parent arrays,
source protection and downstream continuation. No terrain is shaped here.
"""
import ast, hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1]
parent=p/'l3_source_support_v19.py'
assert hashlib.sha256(parent.read_bytes()).hexdigest()=='cb03ce2ef375348d8d4111be52143411d8b8009cef4e9f0abc8a8c0cf0f6c9b5'
s=parent.read_text(encoding='utf-8')
addition='''
def nested_source_support(native, native_geometry, cut_global_yx):
    """Retain complete nested upstream closure and the unchanged parent context.

    This prepares constraints, never fine morphology. ALL terrain subclasses
    still require 6-12 varied qualified GIS/image references and real pre/post
    comparison. A native closure does not certify fine-grid drainage.
    """
    from numba import njit
    import cearoi_erosion_v4 as E
    import cearoi_route_v3 as R
    z=np.asarray(native['height']); basin=np.asarray(native['basin'])
    if z.ndim!=2 or basin.shape!=z.shape or basin.dtype.kind!='b':
        raise ValueError('Native basin registration')
    h,w=z.shape;oy,ox=map(int,native['origin_yx'])
    cy,cx=np.asarray(cut_global_yx,dtype=int)-[oy,ox]
    if not (0<=cy<h and 0<=cx<w and basin[cy,cx]):
        raise ValueError('Nested cut outside parent basin')
    geom=native_geometry.geom_grid(np.arange(h)+oy,np.arange(w)+ox)
    recv,_=njit(cache=False)(E.steepest_receivers.py_func)(
        z.astype(float).ravel(),np.zeros(z.size,bool),
        *[geom[k].ravel() for k in ('gyy','gxy','gyx','gxx')],h,w,False)
    order,acyclic=njit(cache=False)(R.kahn_order.py_func)(recv,np.ones(z.size,bool))
    if not acyclic:raise ValueError('Native receiver cycle')
    bf=basin.ravel();ids=np.flatnonzero(bf);parent_cut=int(native['cut_yx'][0]*w+native['cut_yx'][1])
    links=np.flatnonzero(recv>=0)
    if np.any((~bf[links])&bf[recv[links]]):raise ValueError('Unknown parent inflow')
    if np.any(recv[ids]<0) or not np.array_equal(ids[~bf[recv[ids]]],[parent_cut]):
        raise ValueError('Parent closure differs from saved proof')
    cut=int(cy*w+cx);selected=np.zeros(z.size,bool);selected[cut]=True
    for i in order[::-1]:
        q=recv[i]
        if bf[i] and q>=0 and selected[q]:selected[i]=True
    own=np.flatnonzero(selected)
    if not np.array_equal(own[~selected[recv[own]]],[cut]):
        raise ValueError('Nested closure has another exit')
    path=[];i=cut
    while i!=parent_cut:
        if i in path or not bf[i]:raise ValueError('Broken parent continuation')
        path.append(i);i=int(recv[i])
    path.append(parent_cut)
    result={k:np.array(v,copy=True) for k,v in native.items()}
    result['basin']=selected.reshape(z.shape);result['cut_yx']=np.array([cy,cx])
    return result,dict(native_basin_cells=int(selected.sum()),
        area_km2=float(geom['area_km2'].ravel()[selected].sum()),
        cut_yx=[int(cy+oy),int(cx+ox)],
        unchanged_path_to_parent_cut_yx=[[int(i//w+oy),int(i%w+ox)] for i in path],
        source_parent_basin_cells=int(basin.sum()),
        unchanged_arrays=[k for k in native if k not in ('basin','cut_yx')],
        status='NESTED_NATIVE_CLOSURE_NOT_FINE_TERRAIN')

'''
at=s.index('def plan_fine_frame(')
t=s[:at]+addition+s[at:]
funcs=lambda x:{n.name:ast.dump(n) for n in ast.parse(x).body if isinstance(n,ast.FunctionDef)}
old,new=funcs(s),funcs(t)
assert all(new[k]==v for k,v in old.items())
(p/'l3_source_support_v20.py').write_text(t,encoding='utf-8',newline='\n')
print('source-support v20 installed; all inherited function ASTs identical')
