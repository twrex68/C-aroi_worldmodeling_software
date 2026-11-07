"""Add optional production receiving-coverage admission to integrity11.
REUSE CHECK: integrity11 already propagates required destinations through
actual E7/S23 graphs. Extend that line; no replacement route or repair engine.
Legacy correction and its accepted artifacts remain unchanged.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_drainage_integrity_v11.py').read_text(encoding='utf-8')
extra=r'''
def receiving_reference_coverage(reference_m, surface_m, required, expected_terminals,
                                 profile_coverage, bank_coverage, rejected_profile,
                                 metric, *, closure_limit=16):
    """Read-only numerical coverage gate, never a morphology classifier.

    ALL terrain families require 6-12 qualified GIS/imagery examples before
    and after shaping. Coverage masks must be bound by the calling producer
    to actually reviewed profile/bank evidence, not synthesized from source IDs.
    Authored features and permitted sink identities remain explicit. Numerical
    frame edges are not rivers or outlets; only declared terminal cells may be
    receiving boundary ports. Missing banks cannot be inferred from a dry route.
    """
    import cearoi_erosion_v7 as engine
    import l3_source_support_v23 as support
    from scipy import ndimage
    b=np.asarray(reference_m);z=np.asarray(surface_m);need=np.asarray(required)
    targets=np.asarray(expected_terminals);pc=np.asarray(profile_coverage)
    bc=np.asarray(bank_coverage);rejected=np.asarray(rejected_profile)
    if b.ndim!=2 or any(a.shape!=b.shape for a in (z,need,targets,pc,bc,rejected)):
        raise ValueError('Registered receiving-evidence arrays required')
    if any(a.dtype.kind!='b' for a in (need,pc,bc,rejected)) or targets.dtype.kind not in 'iu':
        raise ValueError('Boolean evidence masks and integer destinations required')
    if not np.isfinite(b).all() or not np.isfinite(z).all() or not need.any():
        raise ValueError('Finite beds and nonempty obligations required')
    if np.any(targets[need]<0) or np.any(targets[need]>=b.size) or type(closure_limit) is not int or closure_limit<1:
        raise ValueError('Explicit terminal identities and finite closure guard required')
    h,w=b.shape;valid=np.ones(b.shape,bool);seed=np.zeros(b.size,bool);seed[np.unique(targets[need])]=True
    args=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
    routes=njit(cache=False)(engine.dinf_receivers.py_func);graphs=[]
    for bed in (b,z):
        raw=support.raw_drainage_transfer(bed,valid,metric)
        rec=routes(bed.ravel(),seed,*args,h,w,False,engine._F_CDY,engine._F_CDX,engine._F_DDY,engine._F_DDX)
        graphs.append((np.argsort(bed.ravel()).astype(np.int32),rec,raw))
    prior=graphs[0][2];reference_destination_pass=bool(np.array_equal(prior['terminals'][need],targets[need]))
    active=need.ravel().copy();expected=prior['terminals'].ravel().copy();expected[need.ravel()]=targets[need]
    conflicts=[];closed=False;reference_bad=0
    for iteration in range(closure_limit):
        before=active.copy()
        for gi,(order,rec,raw) in enumerate(graphs):
            labels,bad,conflict=_required_profile_terminals(order,*rec[:4],raw['receivers'].ravel(),active,expected)
            if conflict>=0:conflicts.append(int(conflict))
            reached=labels>=0
            if gi==0:reference_bad=int(bad.sum())
            active|=reached;expected[reached]=labels[reached]
        if np.array_equal(active,before):closed=True;break
    active=active.reshape(b.shape);ports=seed.reshape(b.shape)
    edge=np.zeros(b.shape,bool);edge[[0,-1],:]=True;edge[:,[0,-1]]=True
    # This one-cell stencil is only the minimum numerical read support.
    # A bound reviewed bank mask must ALSO contain its complete geomorphic extent.
    stencil=ndimage.binary_dilation(active&~ports,structure=np.ones((3,3),bool))
    boundary=active&edge&~ports;missing_profile=active&~pc
    missing_bank=stencil&~bc;bad_profile=active&rejected
    reasons=[]
    for failed,name in ((not reference_destination_pass or reference_bad>0,'reference_destination'),
                        (bool(conflicts),'conflicting_destinations'),(not closed,'incomplete_closure'),
                        (boundary.any(),'receiving_path_on_unqualified_frame_edge'),
                        (missing_profile.any(),'missing_profile_evidence'),
                        (missing_bank.any(),'missing_bank_evidence'),
                        (bad_profile.any(),'known_unqualified_profile')):
        if failed:reasons.append(name)
    report=dict(status='RECEIVING_NUMERICAL_COVERAGE_PASS' if not reasons else 'RECEIVING_ADMISSION_REFUSED',
        passed=not reasons,reasons=reasons,required_cells=int(need.sum()),dependency_cells=int(active.sum()),
        receiving_only_cells=int(np.sum(active&~need)),read_stencil_cells=int(stencil.sum()),
        nonterminal_boundary_cells=int(boundary.sum()),missing_profile_cells=int(missing_profile.sum()),
        missing_bank_cells=int(missing_bank.sum()),known_unqualified_profile_cells=int(bad_profile.sum()),
        closure_rounds=iteration+1,closure_complete=closed,reference_destination_pass=reference_destination_pass,
        reference_bad_terminals=reference_bad,conflicting_destination_cells=sorted(set(conflicts)),
        limitations=['Numerical coverage does not independently certify geomorphic bank width or naturalness.',
                     'Coverage/approval/hash bindings and GIS data must be validated by the producer.',
                     'Changed outputs require independent whole-context readback and visual review.'])
    return report,dict(dependencies=active,read_stencil=stencil,unqualified_boundary=boundary,
                       missing_profile=missing_profile,missing_bank=missing_bank,rejected_profile=bad_profile)

'''
marker='if __name__ == "__main__":\n    main()';assert old.count(marker)==1
new=old.replace(marker,extra+marker);target=p/'l3_drainage_integrity_v12.py';assert not target.exists()
funcs=lambda s:{n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
a,b=funcs(old),funcs(new);assert all(b[k]==v for k,v in a.items());target.write_text(new,encoding='utf-8');print(target)
