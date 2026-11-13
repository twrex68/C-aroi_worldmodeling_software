"""Reuse route v3's compiled graph kernels for identical receiving roots."""
from pathlib import Path


def main():
    root=Path(__file__).resolve().parents[1]
    old=(root/'l3_plains_stage_v139.py').read_text(encoding='utf-8')
    before='''        roots=np.full(src.size,-1,np.int64);roots[receiving.ravel()]=np.flatnonzero(receiving)
        for cell in np.argsort(current.ravel()):
            if r[cell]>=0: roots[cell]=roots[r[cell]]
'''
    assert old.count(before)==1
    text=old.replace(before,'        roots=district_receiving_roots(r,receiving.ravel())\n')
    text+='''

def district_receiving_roots(receiver, ports):
    """Declared-outlet roots, preserving -1 for unaccounted interior terminals.

    REUSE CHECK: route v3 owns topological order and terminal propagation.
    Raw steepest descent has no cycle; malformed or cyclic inputs refuse.
    This replaces the height-sort/Python walk without changing its semantics.
    """
    import cearoi_route_v3 as route
    r=np.asarray(receiver);p=np.asarray(ports)
    if (r.ndim!=1 or r.dtype.kind not in 'iu' or p.shape!=r.shape or p.dtype!=bool
            or not r.size or np.any(r>=r.size) or np.any(r < -1) or np.any(r[p]>=0)):
        raise ValueError('Registered raw receivers and terminal outlet flags required')
    order,acyclic=route.kahn_order(r,np.ones(r.size,bool))
    if not acyclic:raise ValueError('Raw receiving graph contains a cycle')
    roots=route.destinations(order,r,p)
    roots[~p[roots]]=-1
    return roots
'''
    p=root/'l3_plains_stage_v140.py';assert not p.exists();p.write_bytes(text.encode('utf-8'))


if __name__=='__main__':main()
