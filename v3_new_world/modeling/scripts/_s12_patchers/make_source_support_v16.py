"""Add opt-in dependency support for already connected prescribed approaches.
REUSE CHECK: v15 owns native water/held semantics; E4 owns physical receivers.
An input path and every candidate neighbor determine its exact steepest descent.
Holding that minimal stencil BEFORE an operation preserves the receiving water
without a new carving equation, arbitrary corridor width or final repair clamp.
"""
import ast,hashlib,os
from pathlib import Path

ADDITION='''

def source_route_support(height, water, sources, geom):
    """Return the exact D8 dependency stencil of source-to-water input paths.

    Each step depends only on the center and its eight neighbors, their heights
    and the fixed metric. Holding this one-cell stencil makes the same receiver
    choice invariant, including tie ordering. A sheet edge is not receiving
    water. Already unresolved paths are reported, not silently certified.
    """
    import cearoi_erosion_v4 as E4
    from scipy import ndimage as nd
    H,W=height.shape
    if water.shape!=height.shape or sources.shape!=height.shape:
        raise ValueError('Route source registration')
    edge=np.zeros((H,W),bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True
    metric=[np.ascontiguousarray(geom[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
    recv,dist=E4.steepest_receivers(np.asarray(height,np.float64).ravel(),water|edge,*metric,H,W,False)
    del dist,metric
    support=np.zeros(H*W,bool);records=[];unresolved=0
    for source in np.flatnonzero(sources & ~water):
        current=int(source);path=[]
        for _ in range(H*W):
            path.append(current)
            if water.flat[current]:
                support[path]=True
                records.append(dict(source_index=int(source),terminal_index=current,path_cells=len(path)))
                break
            nxt=int(recv[current])
            if nxt<0:unresolved+=1;break
            current=nxt
        else:raise ValueError('Input route failed to terminate')
    path_cells=int(support.sum())
    support=nd.binary_dilation(support.reshape(H,W),structure=np.ones((3,3),bool))
    return support,dict(connected_sources=len(records),unresolved_sources=unresolved,
        path_cells=path_cells,dependency_cells=int(support.sum()),routes=records,
        rule='Exact incoming D8 route plus eight-neighbor receiver dependency; bind before operations')


def bind_native_routes(native, field, window, height, slug, origin=(0,0)):
    """Opt-in whole-sheet binding; callers include the support in operation locks."""
    import cearoi_s12_sheet_geom_v1 as SG
    if tuple(origin)!=(0,0) or height.shape!=field['source_cls'].shape:
        raise ValueError('Prescribed route ownership requires full-sheet input support')
    H,W=height.shape;geometry=SG.sheet_geom(slug,H,W)
    geom=geometry.geom_grid(np.arange(H),np.arange(W))
    sources=field['source_valley_active'][window]|field['outlets'][window]
    support,report=source_route_support(height,native['water'],sources,geom)
    native['route_support']=support;native['route_report']=report
    native['held']=native['held']|support
    return native
'''

def main():
    here=Path(__file__).resolve().parents[1];parent=here/'l3_source_support_v15.py'
    assert hashlib.sha256(parent.read_bytes()).hexdigest()=='44e0728b9afa064b3fc799b13d1412363bdc9cfbc3edbe0f4d05340021fd4109'
    original=parent.read_text(encoding='utf8');body=original+ADDITION;ast.parse(body)
    assert body[:len(original)]==original
    out=here/'l3_source_support_v16.py';assert not out.exists()
    with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
