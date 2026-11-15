"""Evidence-only bound-source trace for the er14 and jt14 shared trees.

Serves S1 (repair the frozen failure fixture). No rerouting, no fit, no new heights.
REUSE CHECK: reuses dc._inward_up/_inward_down (rounding primitives only) and the saved
er14/jt14 arrays. The traversal, closure and source attribution are written here and are
compared bit for bit with the saved closed intervals from dc._close_witness_intervals.
"""
import argparse,hashlib,json,math,sys,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    sys.path.insert(0,str(D))
    from closure import closure
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    er=read(E/'er14/probe_r1/out/REPORT.json');assert sha(E/'er14/probe_r1/out/PROPOSALS.npz')==er['arrays_sha256']
    for rel,digest in er['sources'].items():assert sha(a.root/rel)==digest,rel
    jt=read(E/'jt14/probe_r1/out/REPORT.json')
    z=load(E/'er14/probe_r1/out/PROPOSALS.npz');prior=load(E/'jt14/probe_r1/out/PAIRED.npz');old=load(E/'cg14/probe_r3/out/FIELDS.npz')
    base,cut,ports,fixed=(prior[k] for k in ('base','cut','ports','fixed'));shape=base.shape;h,w=shape;n=base.size
    ir,fr=prior['initial_reference'].astype(float),prior['final_reference'].astype(float);icap,fcap=jt['initial_cap_m'],jt['final_cap_m']
    lower,upper,floor=prior['lower'],prior['upper'],prior['floor']
    fs=lambda v:math.fsum(np.asarray(v,float).ravel())
    budget={'initial':fs((old['initial_m'].astype(float)-ir)**2),'final':fs((old['height_m'].astype(float)-fr)**2)}
    assert budget['initial']==21972210.57212999 and budget['final']==3589530.4949564757
    stage={'initial':(ir,cut),'final':(fr,np.zeros(shape))}
    def pen(ref,lo,hi,shift):return (np.clip(ref,lo.astype(float)+shift,hi.astype(float)+shift)-ref)**2
    # Which original term defines each own box side (before float32 inward rounding).
    lterms=np.stack([prior['initial_physical_lower'].astype(float)-cut,ir-icap-cut,fr-fcap]);uterms=np.stack([prior['initial_physical_upper'].astype(float)-cut,ir+icap-cut,fr+fcap])
    lkind=np.argmax(lterms,0);ukind=np.argmin(uterms,0)
    lnames=np.array(['initial_physical_lower','initial_error_cap_lower','final_error_cap_lower','fixed_control','port']);unames=np.array(['initial_physical_upper','initial_error_cap_upper','final_error_cap_upper','fixed_control','port'])
    lkind[fixed]=3;ukind[fixed]=3;lkind[ports]=4;ukind[ports]=4
    allpath={k:fs(pen(stage[k][0],floor,upper,stage[k][1])) for k in stage};ownbox={k:fs(pen(stage[k][0],lower,upper,stage[k][1])) for k in stage}
    trees={'er14_prior_pair_guided':(z['prior_pair_guided_receiver'],z['prior_pair_guided_drop'],z['prior_pair_guided_closed_lower'],z['prior_pair_guided_closed_upper']),
        'jt14_joint':(prior['selected_receiver'],prior['selected_drop'],prior['selected_lower'],prior['selected_upper'])}
    rows={};arrays={}
    def conc(values):
        v=np.sort(values[values>0])[::-1];c=np.cumsum(v);t=c[-1] if len(c) else 0.
        return dict(sources=int(len(v)),total=float(t),top1=float(v[:1].sum()),top10=float(v[:10].sum()),top100=float(v[:100].sum()),
            sources_for_half=int(np.searchsorted(c,.5*t)+1) if len(c) else 0,sources_for_90pct=int(np.searchsorted(c,.9*t)+1) if len(c) else 0)
    for name,(r,d,slo_saved,shi_saved) in trees.items():
        rr=r.ravel().astype(np.int64);dd=d.ravel()
        ok,lo,hi,slo,shi,dlo,dhi,order=closure(lower.ravel(),upper.ravel(),rr,dd)
        assert ok and np.array_equal(rr<0,ports.ravel())                       # acyclic, every cell reaches a port
        assert np.array_equal(lo,slo_saved.ravel()) and np.array_equal(hi,shi_saved.ravel()) and np.all(lo<=hi)
        lo2,hi2=lo.reshape(shape),hi.reshape(shape);row=dict(cells=n,changed_receivers_vs_floor_tree=int(np.count_nonzero(r!=prior['floor_receiver'])),
            cells_closed_lower_above_all_path_floor=int(np.count_nonzero(lo2>floor)),cells_closed_upper_below_box_upper=int(np.count_nonzero(hi2<upper)))
        assert np.all(lo2>=floor)                                               # all-path floor is necessary for this tree too
        for s,(ref,shift) in stage.items():
            c=pen(ref,lo2,hi2,shift);call=pen(ref,floor,upper,shift);cbox=pen(ref,lower,upper,shift)
            below=ref<lo2.astype(float)+shift;above=ref>hi2.astype(float)+shift;assert not np.any(below&above)
            lower_only=pen(ref,lo2,upper,shift);upper_only=pen(ref,lower,hi2,shift)
            assert np.allclose(c,np.maximum(lower_only,upper_only))
            excess=c-call;total=fs(c)
            ownlow=below&(slo.reshape(shape)==np.arange(n).reshape(shape));ownup=above&(shi.reshape(shape)==np.arange(n).reshape(shape))
            st=dict(sse_lower_bound=total,budget=budget[s],over_budget=total-budget[s],all_path_bound=allpath[s],own_box_bound=ownbox[s],excess_over_all_path=total-allpath[s],
                lower_side=dict(cells=int(below.sum()),bound=fs(c[below]),excess_over_all_path=fs(excess[below]),own_box_cells=int(ownlow.sum()),own_box_bound=fs(c[ownlow]),
                    propagated_cells=int((below&~ownlow).sum()),propagated_bound=fs(c[below&~ownlow])),
                upper_side=dict(cells=int(above.sum()),bound=fs(c[above]),excess_over_all_path=fs(excess[above]),own_box_cells=int(ownup.sum()),own_box_bound=fs(c[ownup]),
                    propagated_cells=int((above&~ownup).sum()),propagated_bound=fs(c[above&~ownup])),
                all_path_floor_part_inside_lower_side=fs(call[below]),all_path_floor_part_on_upper_side_cells=fs(call[above]))
            for side,mask,src,depth,kind,names in [('lower',below,slo,dlo,lkind,lnames),('upper',above,shi,dhi,ukind,unames)]:
                ids=np.flatnonzero(mask.ravel());sources=src[ids];bysrc=np.bincount(sources,weights=excess.ravel()[ids],minlength=n);bysrc_c=np.bincount(sources,weights=c.ravel()[ids],minlength=n)
                kinds={str(names[k]):dict(sources=int(np.count_nonzero((bysrc_c>0)&(kind.ravel()==k))),cells=int(np.count_nonzero(kind.ravel()[sources]==k)),
                    bound=float(bysrc_c[kind.ravel()==k].sum()),excess_over_all_path=float(bysrc[kind.ravel()==k].sum())) for k in range(5)}
                dep=depth[ids];wts=c.ravel()[ids]
                top=np.argsort(-bysrc_c)[:15]
                st[side+'_side'].update(source_kinds=kinds,concentration_of_bound=conc(bysrc_c),concentration_of_excess=conc(bysrc),
                    chain_edges=dict(maximum=int(dep.max()) if len(dep) else 0,median=float(np.median(dep)) if len(dep) else 0.,
                        bound_weighted_mean=float((dep*wts).sum()/wts.sum()) if len(dep) and wts.sum() else 0.,zero_edge_cells=int((dep==0).sum())),
                    top_sources=[dict(y=int(i//w),x=int(i%w),kind=str(names[kind.ravel()[i]]),bound=float(bysrc_c[i]),excess_over_all_path=float(bysrc[i]),
                        cells=int(np.count_nonzero(sources==i)),fixed=bool(fixed.ravel()[i])) for i in top if bysrc_c[i]>0])
                arrays[f'{name}_{s}_{side}_source_bound']=bysrc_c.reshape(shape)
            # Which cells would have to improve to pass: largest tree-specific excess first.
            e=np.sort(excess.ravel())[::-1];ce=np.cumsum(e);need=total-budget[s]
            st['cells_with_positive_excess']=int((e>0).sum());st['cells_with_negative_excess']=int((e<0).sum())
            st['largest_excess_cells_needed_to_remove_over_budget']=int(np.searchsorted(ce,need)+1) if need>0 else 0
            row[s]=st;arrays[f'{name}_{s}_excess']=excess;arrays[f'{name}_{s}_side']=(below.astype(np.int8)-above.astype(np.int8))
        arrays.update({name+'_lower_source':slo.reshape(shape),name+'_upper_source':shi.reshape(shape),name+'_lower_chain':dlo.reshape(shape),name+'_upper_chain':dhi.reshape(shape)})
        rows[name]=row
    g=rows['er14_prior_pair_guided'];assert abs(g['final']['sse_lower_bound']-er['proposals']['prior_pair_guided']['sse_lower_bounds']['final'])<1e-6
    assert abs(g['initial']['sse_lower_bound']-er['proposals']['prior_pair_guided']['sse_lower_bounds']['initial'])<1e-6
    np.savez_compressed(a.out/'TRACE.npz',lower_kind=lkind.astype(np.int8),upper_kind=ukind.astype(np.int8),**arrays)
    save(a.out/'REPORT.json',dict(passed=True,cells=n,fixed_cells=int(fixed.sum()),ports=int(ports.sum()),budgets=budget,all_path_bounds=allpath,own_box_bounds=ownbox,
        trees=rows,arrays_sha256=sha(a.out/'TRACE.npz'),prototype_sha256={k:sha(D/k) for k in ('trace.py','closure.py')},
        sources={q.relative_to(a.root).as_posix():sha(q) for q in [E/'er14/probe_r1/out/PROPOSALS.npz',E/'er14/probe_r1/out/REPORT.json',E/'jt14/probe_r1/out/PAIRED.npz',E/'jt14/probe_r1/out/REPORT.json',E/'cg14/probe_r3/out/FIELDS.npz']},
        scope='Diagnosis of two already refused fixed-incision shared trees. No rerouting, no fit, no new heights, no changed reference, control, cap or range.',
        production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
