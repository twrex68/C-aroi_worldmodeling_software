"""Trace actual v146 proposal conflicts on the frozen bf14 fixture.

REUSE CHECK: drainage_contracts supplies the actual flood/closure/selection;
bf14 supplies frozen inputs and output identities. Its reports count conflicts
but do not retain their source bounds. The diagnostic below tags those sources
without changing the producer or selecting a new terrain recipe.
"""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from numba import njit
    import l3_plains_stage_v146 as producer
    import world_model.drainage_contracts as dc
    B=D.parent/'bf14';S=B/'baseline_r1/out';config=read(S/'CONFIG.json');oldreport=read(S/'REPORT.json')
    assert sha(S/'INPUTS.npz')==config['inputs_sha256'] and sha(S/'FIELDS.npz')==oldreport['fields_sha256']
    for rel,digest in config['code'].items():assert sha(a.root/rel)==digest,rel
    with np.load(S/'FIELDS.npz',allow_pickle=False) as archive:
        saved={key:archive[key] for key in archive.files}
    z=saved['baseline_m'];authored=saved['authored_fixed'];context=saved['context_fixed'];ports=saved['outlets']
    fixed=authored|context;n=z.size;h,w=z.shape
    _,geometry=producer.district_latlon_geometry(config['frame'],z.shape)
    vectors=tuple(np.asarray(geometry[k],dtype=float).ravel() for k in ('gyy','gxy','gyx','gxx'))
    distance=producer.district_control_distance(authored,context,config['frame'])
    taper=producer.smoothstep(np.clip(distance/config['taper_m'],0,1))
    budget=config['construction']['max_initial_adjustment_m']*taper
    wish=(z.astype(float)+saved['requested_initial_delta_m']).astype(np.float32);wish[fixed]=z[fixed]
    lower,upper=dc._rounded_interval(z.ravel().astype(float)-budget.ravel(),z.ravel().astype(float)+budget.ravel())
    lower[fixed.ravel()]=upper[fixed.ravel()]=z.ravel()[fixed.ravel()]
    # Observe the actual helper's closure arguments and return the unmodified
    # original result. No source edit, topology injection or replacement fitter.
    captured=[];original_close=dc._close_witness_intervals
    def observe(lo,hi,receiver,order,drops):
        result=original_close(lo,hi,receiver,order,drops)
        captured.append(tuple(v.copy() for v in (lo,hi,receiver,order,drops,*result)))
        return result
    dc._close_witness_intervals=observe
    try:
        result=dc.project_requested(z,wish,fixed,ports,geometry,down_m=budget,up_m=budget,
            minimum_grade=config['construction']['minimum_grade'],selection='bounded_tree_l2',path_guidance='request_floor')
    finally:dc._close_witness_intervals=original_close
    initial,closedlo,closedhi,receiver,drops,meta=result
    assert len(captured)==2
    for value,key in [(initial,'initial_m'),(closedlo,'initial_lower_m'),(closedhi,'initial_upper_m'),
                      (receiver.reshape(z.shape),'initial_witness_receiver'),(drops.reshape(z.shape),'initial_witness_drop_m')]:
        assert np.array_equal(value,saved[key]),key
    newreport=read(B/'compare_r1/out/REPORT.json')
    assert meta==newreport['generation']['initial_witness']
    base_capture,proposal=captured
    openlo,openhi,pr,po,pd,pl,ph=proposal
    error=meta['error_bracket_m'][1]
    expectedlo,expectedhi=dc._rounded_interval(np.maximum(lower.astype(float),wish.ravel().astype(float)-error),
        np.minimum(upper.astype(float),wish.ravel().astype(float)+error))
    assert np.array_equal(openlo,expectedlo) and np.array_equal(openhi,expectedhi)
    assert np.array_equal(openlo,base_capture[0]) and np.array_equal(openhi,base_capture[1])
    assert int(np.sum(pl>ph))==meta['guidance_conflicting_cells']==127
    clipped=np.clip(wish.ravel(),lower,upper)
    grade=config['construction']['minimum_grade']
    provisional,rr,ro,rd=dc._interval_flood(z.ravel(),clipped,np.full(n,np.finfo(np.float32).max,np.float32),
        ports.ravel(),vectors,h,w,grade)
    for x,y in [(rr,pr),(ro,po),(rd,pd)]:assert np.array_equal(x,y)

    @njit(cache=True)
    def traced_close(lo,hi,r,order,drop):
        lo=lo.copy();hi=hi.copy();ls=np.arange(len(lo),dtype=np.int32);hs=ls.copy()
        for node in order:
            parent=r[node]
            if parent>=0:
                value=dc._inward_down(hi[node],drop[node])
                if value<hi[parent]:hi[parent]=value;hs[parent]=hs[node]
        for k in range(len(order)-1,-1,-1):
            node=order[k];parent=r[node]
            if parent>=0:
                value=dc._inward_up(lo[parent],drop[node])
                if value>lo[node]:lo[node]=value;ls[node]=ls[parent]
        return lo,hi,ls,hs
    def role(index):
        return 'fixed_pilot' if authored.ravel()[index] else 'fixed_collar' if context.ravel()[index] else 'editable'
    def bound_kind(index,side,box):
        if fixed.ravel()[index]:return role(index)
        if box=='physical':return 'physical_adjustment'
        tight=(openlo[index]>lower[index]) if side=='lower' else (openhi[index]<upper[index])
        return 'request_error' if tight else 'physical_adjustment'
    outputs=dict(base=z,wish=wish,fixed=fixed,authored=authored,context=context,ports=ports,budget=budget,
        physical_lower=lower,physical_upper=upper,open_lower=openlo,open_upper=openhi,
        proposal_receiver=pr,proposal_order=po,proposal_drop=pd,proposal_levels=provisional,
        baseline_receiver=base_capture[2],baseline_order=base_capture[3],baseline_drop=base_capture[4],
        baseline_closed_lower=base_capture[5],baseline_closed_upper=base_capture[6],baseline_initial=initial)
    diagnostics={};chains={}
    for box,lo,hi in [('minimax',openlo,openhi),('physical',lower,upper)]:
        cl,ch,ls,hs=traced_close(lo,hi,pr,po,pd)
        expected=original_close(lo,hi,pr,po,pd)
        assert np.array_equal(cl,expected[0]) and np.array_equal(ch,expected[1])
        outputs.update({box+'_closed_lower':cl,box+'_closed_upper':ch,box+'_lower_source':ls,box+'_upper_source':hs})
        rows=[];pairs=set()
        for node in np.flatnonzero(cl>ch):
            us,ds=int(hs[node]),int(ls[node]);path=[us]
            while path[-1]!=ds:
                parent=int(pr[path[-1]]);assert parent>=0 and len(path)<=n;path.append(parent)
            assert int(node) in path
            length=sum(float(np.hypot((v//w-u//w)*vectors[0][u],(v%w-u%w)*vectors[3][u])*1000.) for u,v in zip(path,path[1:]))
            continuous=float(lo[ds])+sum(float(pd[u]) for u in path[:-1])-float(hi[us])
            pair=(us,ds);pairs.add(pair)
            rows.append(dict(cell=int(node),yx=[int(node//w),int(node%w)],cell_role=role(node),
                upper_source=us,lower_source=ds,upper_source_role=role(us),lower_source_role=role(ds),
                upper_bound_kind=bound_kind(us,'upper',box),lower_bound_kind=bound_kind(ds,'lower',box),
                upper_source_bound_m=float(hi[us]),lower_source_bound_m=float(lo[ds]),
                conflict_gap_m=float(cl[node])-float(ch[node]),continuous_endpoint_excess_m=continuous,
                physical_path_length_m=length,path=path))
        chains[box]=rows
        diagnostics[box]=dict(conflicting_cells=len(rows),unique_endpoint_pairs=len(pairs),
            fixed_conflicting_cells=sum(v['cell_role']!='editable' for v in rows),
            endpoint_kind_pairs=sorted(set(v['upper_bound_kind']+' -> '+v['lower_bound_kind'] for v in rows)),
            maximum_gap_m=max((v['conflict_gap_m'] for v in rows),default=0.),
            continuous_conflicts=sum(v['continuous_endpoint_excess_m']>0 for v in rows),
            rounding_only_conflicts=sum(v['continuous_endpoint_excess_m']<=0 for v in rows),
            unique_upper_sources=sorted(set(v['upper_source'] for v in rows)),
            unique_lower_sources=sorted(set(v['lower_source'] for v in rows)))
    # Fixed ceilings only: the single counterfactual declared before execution.
    ceilings=np.full(n,np.finfo(np.float32).max,np.float32);ceilings[fixed.ravel()]=z.ravel()[fixed.ravel()]
    cflevel,cfr,cfo,cfd=dc._interval_flood(z.ravel(),clipped,ceilings,ports.ravel(),vectors,h,w,grade)
    reached=np.isfinite(cflevel);cf=dict(reached_cells=int(reached.sum()),complete=len(cfo)==n,
        unreached_fixed_cells=int(np.sum(~reached&fixed.ravel())),pilot_reached=bool(reached[authored.ravel()].all()),
        fixed_ceiling_violations=int(np.sum(cflevel[fixed.ravel()&reached]>z.ravel()[fixed.ravel()&reached])),
        closed_conflicts=None,partial_forest_not_compared_as_improvement=True)
    if cf['complete']:
        cflo,cfhi=original_close(openlo,openhi,cfr,cfo,cfd);cf['closed_conflicts']=int(np.sum(cflo>cfhi))
    outputs.update(counterfactual_levels=cflevel,counterfactual_receiver=cfr,counterfactual_order=cfo,counterfactual_drop=cfd)
    np.savez_compressed(a.out/'ARRAYS.npz',**outputs)
    save(a.out/'CHAINS.json',chains)
    report=dict(passed=True,cells=n,config_sha256=sha(S/'CONFIG.json'),source_fields_sha256=sha(S/'FIELDS.npz'),
        source_v146_report_sha256=sha(B/'compare_r1/out/REPORT.json'),code=config['code'],
        actual_helper_output_matches_saved_initial=True,actual_closure_calls_captured=len(captured),
        reconstructed_proposal_matches_actual_capture=True,intervals=diagnostics,counterfactual=cf,
        minimax_error_bracket_m=meta['error_bracket_m'],arrays_sha256=sha(a.out/'ARRAYS.npz'),chains_sha256=sha(a.out/'CHAINS.json'),
        tie_policy='Strict bound improvement replaces provenance; equal bounds retain the earlier source. All reported paths are sufficient certificates, not all possible causes.',
        scientific_acceptance=False,morphology_repair_proved=False,real_terrain_attempt=False,production_code_changed=False)
    for rel,digest in config['code'].items():assert sha(a.root/rel)==digest,rel
    save(a.out/'REPORT.json',report)
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
