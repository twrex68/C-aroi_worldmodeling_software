"""Read-only receiving-section transfers; preserve integrity13 routing.
REUSE CHECK: integrity13 blocked raw D8/E7 Dinf and integrity12 coverage.
The latter requires in-array terminal identities. This diagnostic records
actual section crossings without seeding a sink or declaring an external
destination proved. No new router, terrain recipe or admission bypass.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1]
old=(p/'l3_drainage_integrity_v13.py').read_text(encoding='utf-8')
fn=r'''

def audit_receiving_sections(surface_m, required, section, metric, *, block_shape=(256,256)):
    """Trace actual D8/all-positive-Dinf branches to a receiving section.

    ALL terrain families need 6-12 varied fine GIS/imagery examples before
    and after shaping. A computational cut is neither a lake nor a mouth.
    This diagnostic NEVER grants bank, downstream or terrain admission.
    Complete banks and a bound downstream continuation remain separate gates.
    """
    from scipy import ndimage
    z=np.asarray(surface_m);need=np.asarray(required);cut=np.asarray(section)
    if z.ndim!=2 or any(a.shape!=z.shape or a.dtype.kind!='b' for a in (need,cut)):
        raise ValueError('Registered boolean obligations and section required')
    if not np.isfinite(z).all() or not need.any() or not cut.any():
        raise ValueError('Finite surface and nonempty obligations/section required')
    h,w=z.shape;n=z.size
    receivers=np.full((3,n),-1,np.int32)
    fractions=np.zeros((2,n),np.float64)
    for box,d8,di in iter_raw_route_blocks(z,np.zeros(z.shape,bool),metric,block_shape):
        y0,y1,x0,x1=box;sl=np.s_[y0:y1,x0:x1]
        receivers[0].reshape(z.shape)[sl]=d8
        for j in range(2):
            receivers[j+1].reshape(z.shape)[sl]=di[j]
            fractions[j].reshape(z.shape)[sl]=di[j+2]
    @njit(cache=False)
    def trace(order,rec,frac,initial,section):
        active=initial.copy();bad=np.zeros(len(initial),np.bool_)
        edges=np.zeros((3,len(initial)),np.bool_)
        for p in order:
            if not active[p]:continue
            has=False;dinf_weight=0.
            for k in range(3):
                q=rec[k,p]
                if k>0 and frac[k-1,p]<=0:continue
                if q<0:continue
                if k>0:dinf_weight+=frac[k-1,p]
                has=True
                if section[p] and not section[q]:edges[k,p]=True
                else:active[q]=True
            if not has or rec[0,p]<0 or abs(dinf_weight-1.)>1e-6:bad[p]=True
        return active,bad,edges
    active,bad,cross=trace(np.argsort(z.ravel())[::-1].astype(np.int32),receivers,
                           fractions,need.ravel(),cut.ravel())
    kinds,src=np.nonzero(cross);dst=receivers[kinds,src]
    weights=np.ones(len(src));sel=kinds>0
    weights[sel]=fractions[kinds[sel]-1,src[sel]]
    active=active.reshape(z.shape);bad=bad.reshape(z.shape)
    edge=np.zeros(z.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True
    exitmask=np.zeros(z.shape,bool);exitmask.ravel()[dst]=True
    touched=active|exitmask
    stencil=ndimage.binary_dilation(touched,np.ones((3,3),bool))
    boundary=touched&edge
    positive_drop=bool(len(src) and np.all(z.ravel()[src]>z.ravel()[dst]))
    passed=bool(not bad.any() and not boundary.any() and positive_drop)
    rows=np.column_stack((kinds,src,dst))
    report=dict(status='SECTION_TRANSFER_NUMERICAL_PASS_EXTERNAL_CONTINUATION_PENDING' if passed else 'SECTION_TRANSFER_INCOMPLETE',
        numerical_pass=passed,physical_admission=False,required_cells=int(need.sum()),
        dependency_cells=int(active.sum()),section_cells_reached=int(np.sum(active&cut)),
        outgoing_links_by_kernel=[int(np.sum(kinds==k)) for k in range(3)],
        unresolved_sink_cells=int(bad.sum()),missing_outside_stencil_cells=int(boundary.sum()),
        all_crossings_strictly_descending=positive_drop,terrain_changed=False,forced_outlet_seeds=0,
        limitations=['Raw section crossings are not proof of the external receiving destination.',
                    'One-cell stencil is numerical support, not complete geomorphic banks.',
                    'Caller must bind reviewed bank/profile evidence and independently verified continuation before production.'])
    return report,dict(dependencies=active,unresolved_sinks=bad,read_stencil=stencil,
                       crossing_kernel_source_receiver=rows,crossing_weights=weights)

'''
marker='if __name__ == "__main__":\n    main()'
assert old.count(marker)==1
new=old.replace(marker,fn+marker)
ast.parse(new)
target=p/'l3_drainage_integrity_v14.py'
assert not target.exists()
target.write_text(new,encoding='utf-8')
print(target)
