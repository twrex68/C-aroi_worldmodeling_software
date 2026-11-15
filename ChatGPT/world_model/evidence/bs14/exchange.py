"""Evidence-only bounded receiver exchanges on the two refused shared trees, after trace_r1.

Serves S1. Predeclared, no weight or parameter sweep:
 * starts: the jt14 joint tree and the er14 prior-pair-guided tree, nothing else;
 * candidates: the top 300 upper-bound source cells of the final stage (trace finding) and up to
   8 cells downstream of each; each may take any other D8 neighbour as receiver;
 * a move is kept only if the tree stays acyclic with every cell reaching a port, the closed
   intervals stay non-empty, the final SSE lower bound strictly falls and the initial SSE lower
   bound does not rise; at most two passes;
 * original boxes, references, controls, incision, grade law, budgets and ranges are unchanged.
If both per-stage lower bounds pass: one fit with the original unweighted objective, then every
original gate and the unchanged morphology referee. Passing a bound is not acceptance.
Also measured, with the same referee and no fitting: the error-ideal all-path field
clip(final_reference, all_path_floor, upper), which no shared tree can beat cell by cell.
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
    from numba import njit
    sys.path.insert(0,str(D));sys.path.insert(0,str(E/'jt14'))
    from closure import closure
    import cearoi_erosion_v4 as erosion
    from world_model import drainage_contracts as dc
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology
    from diagnostics import summarize
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    tr=read(D/'trace_r1/out/REPORT.json');assert tr['passed'] and sha(D/'trace_r1/out/TRACE.npz')==tr['arrays_sha256']
    for rel,digest in tr['sources'].items():assert sha(a.root/rel)==digest,rel
    trace=load(D/'trace_r1/out/TRACE.npz');z=load(E/'er14/probe_r1/out/PROPOSALS.npz');prior=load(E/'jt14/probe_r1/out/PAIRED.npz');old=load(E/'cg14/probe_r3/out/FIELDS.npz')
    saved=load(E/'hg14/focused_r1/out/REFUSAL_INPUTS.npz');cfg=read(E/'bf14/baseline_r1/out/CONFIG.json');grade=cfg['construction']['minimum_grade']
    geometry={k[9:]:v for k,v in saved.items() if k.startswith('geometry_')};vec=tuple(np.asarray(geometry[k],float).ravel() for k in ('gyy','gxy','gyx','gxx'))
    base,cut,ports,fixed,mask=(prior[k] for k in ('base','cut','ports','fixed','mask'));shape=base.shape;h,w=shape;n=base.size
    irf,frf=prior['initial_reference'],prior['final_reference'];ir,fr=irf.astype(float).ravel(),frf.astype(float).ravel();cutf=cut.ravel();basef=base.ravel();portf=ports.ravel()
    lower,upper,floor=prior['lower'].ravel(),prior['upper'].ravel(),prior['floor'].ravel()
    fs=lambda v:math.fsum(np.asarray(v,float).ravel());budget=tr['budgets']
    def lbs(lo,hi):
        lo=lo.astype(float);hi=hi.astype(float)
        return fs((np.clip(fr,lo,hi)-fr)**2),fs((np.clip(ir,lo+cutf,hi+cutf)-ir)**2)
    def quick(lo,hi):
        lo=lo.astype(float);hi=hi.astype(float)
        return float(np.sum((np.clip(fr,lo,hi)-fr)**2)),float(np.sum((np.clip(ir,lo+cutf,hi+cutf)-ir)**2))
    @njit(cache=True)
    def law(child,parent,base,cut,v0,v1,v2,v3,w,grade):
        dy=parent//w-child//w;dx=parent%w-child%w
        length=erosion._step_len_m(v0,v1,v2,v3,child,dy,dx);target=grade*length
        fall=float(base[child])-float(base[parent]);initial=min(target,.5*fall) if fall>0 else target
        delta=cut[child]-cut[parent];return max(initial-delta,min(target,delta))
    @njit(cache=True)
    def all_drops(r,base,cut,v0,v1,v2,v3,w,grade):
        out=np.zeros(len(r))
        for i in range(len(r)):
            if r[i]>=0:out[i]=law(i,r[i],base,cut,v0,v1,v2,v3,w,grade)
        return out
    @njit(cache=True)
    def reaches(start,target,r):
        node=start
        while node>=0:
            if node==target:return True
            node=r[node]
        return False
    def morph(field):
        m=generated_metric_summary(field.reshape(shape).astype(np.float32),mask,cfg['frame'])
        return dict(metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)},gate=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support']))
    # Referee sanity and the error-ideal field every shared fixed-incision tree is bounded by.
    below=fr<floor.astype(float);ideal=np.clip(fr,floor.astype(float),upper.astype(float))
    reference_fields=dict(final_reference=morph(fr),retained_old_final=morph(old['height_m'].ravel()),all_path_floor=morph(floor),all_path_error_ideal=morph(ideal))
    m=mask.ravel();headroom=budget['final']-tr['all_path_bounds']['final']
    floor_facts=dict(cells_reference_below_all_path_floor=int(below.sum()),editable_cells=int((~fixed).sum()),measurement_cells=int(m.sum()),
        measurement_cells_reference_below_floor=int((below&m).sum()),measurement_share_below_floor=float((below&m).sum()/m.sum()),
        final_budget_headroom_over_all_path_bound_m2=headroom,
        rms_lift_allowed_above_floor_on_those_cells_m=float(math.sqrt(headroom/below.sum())),
        mean_floor_minus_reference_m=float((floor.astype(float)-fr)[below].mean()),max_floor_minus_reference_m=float((floor.astype(float)-fr)[below].max()),
        note='For any shared fixed-incision field F>=floor: sum over these cells of (F-floor)^2 <= headroom, because (F-ref)^2 >= (floor-ref)^2+(F-floor)^2 there.')
    starts={'jt14_joint':(prior['selected_receiver'],prior['selected_drop']),'er14_prior_pair_guided':(z['prior_pair_guided_receiver'],z['prior_pair_guided_drop'])}
    rows={};arrays={};N8=[(dy,dx) for dy in (-1,0,1) for dx in (-1,0,1) if dy or dx]
    for name,(r0,d0) in starts.items():
        r=r0.ravel().astype(np.int64).copy();d=d0.ravel().copy()
        assert np.array_equal(all_drops(r,basef,cutf,*vec,w,grade),d)            # the drop law here reproduces every stored edge
        ok,lo,hi,slo,shi,dlo,dhi,order=closure(lower,upper,r,d);assert ok and np.all(lo<=hi)
        start_f,start_i=lbs(lo,hi);cur_f,cur_i=quick(lo,hi);log=[];tested=kept=blocked_initial=cyc=empty=0
        for sweep in range(2):
            c=(np.clip(fr,lo.astype(float),hi.astype(float))-fr)**2;above=fr>hi.astype(float)
            bysrc=np.bincount(shi[above],weights=c[above],minlength=n);sources=[int(i) for i in np.argsort(-bysrc)[:300] if bysrc[i]>0];moved=0
            for k in sources:
                chain=[];u=k
                while u>=0 and not portf[u] and len(chain)<9:chain.append(u);u=int(r[u])
                best=None
                for u in chain:
                    keep_r,keep_d=int(r[u]),float(d[u]);uy,ux=divmod(u,w)
                    for dy,dx in N8:
                        y,x=uy+dy,ux+dx
                        if not(0<=y<h and 0<=x<w):continue
                        v=y*w+x
                        if v==keep_r:continue
                        if reaches(v,u,r):cyc+=1;continue
                        r[u]=v;d[u]=law(u,v,basef,cutf,*vec,w,grade);tested+=1
                        ok2,lo2,hi2=closure(lower,upper,r,d)[:3]
                        if ok2 and np.all(lo2<=hi2):
                            f2,i2=quick(lo2,hi2)
                            if f2<cur_f-1e-9:
                                if i2<=cur_i+1e-9:
                                    if best is None or f2<best[0]:best=(f2,i2,u,v,float(d[u]))
                                else:blocked_initial+=1
                        else:empty+=1
                        r[u]=keep_r;d[u]=keep_d
                if best:
                    f2,i2,u,v,dr=best;log.append(dict(sweep=sweep,source=[k//w,k%w],cell=[u//w,u%w],old_receiver=[int(r[u])//w,int(r[u])%w],new_receiver=[v//w,v%w],final_bound=f2,initial_bound=i2))
                    r[u]=v;d[u]=dr;cur_f,cur_i=f2,i2;kept+=1;moved+=1
                    ok,lo,hi,slo,shi,dlo,dhi,order=closure(lower,upper,r,d);assert ok
            if not moved:break
        # Independent re-check of the exchanged tree before any use.
        ok,lo,hi,slo,shi,dlo,dhi,order=closure(lower,upper,r,d);assert ok and np.all(lo<=hi) and np.array_equal(r<0,portf)
        ids=np.flatnonzero(r>=0);assert np.all(np.maximum(abs(r[ids]//w-ids//w),abs(r[ids]%w-ids%w))==1) and np.array_equal(all_drops(r,basef,cutf,*vec,w,grade),d) and np.all(d[ids]>0)
        up=order[::-1].copy();r32=r.astype(np.int32);clo,chi=dc._close_witness_intervals(lower,upper,r32,up,d);assert np.array_equal(clo,lo) and np.array_equal(chi,hi)
        assert np.array_equal(lo[fixed.ravel()],basef[fixed.ravel()]) and np.array_equal(hi[fixed.ravel()],basef[fixed.ravel()])
        end_f,end_i=lbs(lo,hi)
        # Exact continuous single-stage minima on this tree (existing bounded isotonic fitter): tighter necessary bounds than the pointwise clip.
        exact={}
        for s,wish,ref,shift in [('final',fr,fr,0.),('initial',ir-cutf,ir,cutf)]:
            cont,_=dc._least_squares_forest(wish,lo,hi,r32,up,d);exact[s]=fs((cont+shift-ref)**2)
        row=dict(start_bounds=dict(final=start_f,initial=start_i),end_bounds=dict(final=end_f,initial=end_i),budgets=budget,
            candidates_tested=tested,moves_kept=kept,rejected_cycle=cyc,rejected_empty_interval=empty,rejected_only_for_initial_bound=blocked_initial,
            changed_receivers=int(np.count_nonzero(r!=r0.ravel())),pointwise_bounds_pass=dict(final=end_f<=budget['final'],initial=end_i<=budget['initial']),
            exact_single_stage_minimum_sse=exact,exact_minima_pass=dict(final=exact['final']<=budget['final'],initial=exact['initial']<=budget['initial']),
            moves=log[:400],acyclic_all_cells_reach_ports=True,edge_law_and_closure_independently_rechecked=True)
        arrays.update({name+'_receiver':r32.reshape(shape),name+'_drop':d.reshape(shape),name+'_closed_lower':lo.reshape(shape),name+'_closed_upper':hi.reshape(shape)})
        if all(row['pointwise_bounds_pass'].values()):
            wish=.5*(ir-cutf+fr);cont,pooled=dc._least_squares_forest(wish,lo,hi,r32,up,d)
            final=dc._select_witness(np.clip(cont,lo,hi).astype(np.float32),lo,hi,r32,up,d);exact_i=final.astype(float)+cutf;initial=exact_i.astype(np.float32)
            err=lambda zz,ref:dict(maximum_m=float(abs(zz.astype(float)-ref).max()),sse=fs((zz.astype(float)-ref)**2))
            errors=dict(initial=err(initial,ir),final=err(final,fr));caps=dict(initial=66.17204284667969,final=16.56005859375)
            gates={k:dict(sse=errors[k]['sse']<=budget[k],maximum=errors[k]['maximum_m']<=caps[k]) for k in errors}
            F=final.reshape(shape);I=initial.reshape(shape);pa=r[ids];ifall=initial[ids].astype(float)-initial[pa];ffall=final[ids].astype(float)-final[pa]
            dy,dx=pa//w-ids//w,pa%w-ids%w;length=np.hypot(dy*vec[0][ids]+dx*vec[2][ids],dy*vec[1][ids]+dx*vec[3][ids])*1000;target=grade*length
            bf=basef[ids].astype(float)-basef[pa];di=np.zeros(n);df=np.zeros(n);di[ids]=np.where(bf>0,np.minimum(target,.5*bf),target);df[ids]=np.where(ifall>0,np.minimum(target,.5*ifall),target)
            physical=dict(fixed_exact=bool(np.array_equal(I[fixed],base[fixed]) and np.array_equal(F[fixed],base[fixed])),represented_initial=bool(np.array_equal(initial.astype(float),exact_i)),
                cut_exact=bool(np.array_equal(initial.astype(float)-final,cutf)),initial_box=bool(np.all(I>=prior['initial_lower'])&np.all(I<=prior['initial_upper'])),
                initial_edges=bool(np.all(ifall>=di[ids])),final_edges=bool(np.all(ffall>=df[ids])))
            stages=dict(initial_witness_receiver=r32.reshape(shape),witness_receiver=r32.reshape(shape),initial_witness_drop_m=di.reshape(shape),witness_drop_m=df.reshape(shape),requested_carved_m=frf)
            diag=summarize(base,irf,I,F,stages,ports,mask,geometry,cfg['frame'],cfg['ranges']);ph=diag['phases']['final']
            row['fit']=dict(objective='original unweighted sum of both stage squared errors, fitted once',pooled_blocks=int(pooled),errors=errors,error_gates=gates,physical=physical,
                final_morphology=ph['morphology'],final_metrics={k:v for k,v in ph['measurements']['metrics'].items() if not isinstance(v,dict)},
                final_raw_routes=ph['raw_routes'],all_original_gates_pass=bool(all(all(g.values()) for g in gates.values()) and all(physical.values())),
                morphology_repair=bool(all(all(g.values()) for g in gates.values()) and all(physical.values()) and ph['morphology']['passed']))
            arrays.update({name+'_initial':I,name+'_final':F})
        rows[name]=row
    np.savez_compressed(a.out/'EXCHANGE.npz',**arrays)
    save(a.out/'REPORT.json',dict(passed=True,cells=n,referee_fields=reference_fields,floor_facts=floor_facts,ranges=cfg['ranges'],trees=rows,arrays_sha256=sha(a.out/'EXCHANGE.npz'),
        prototype_sha256={k:sha(D/k) for k in ('exchange.py','closure.py')},trace_report_sha256=sha(D/'trace_r1/out/REPORT.json'),
        original_references_controls_limits_unchanged=True,production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
