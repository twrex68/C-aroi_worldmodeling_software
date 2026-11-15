"""Independent immutable-reference, mapping, and failed-box readback."""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from world_model import drainage_contracts as dc
    cfg=read(D.parent/'bf14/baseline_r1/out/CONFIG.json');C=D.parent/'cg14/probe_r3/out'
    oldreport=read(C/'REPORT.json');report=read(D/'probe_r1/out/REPORT.json')
    def load(path):
        with np.load(path,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    old=load(C/'FIELDS.npz');new=load(D/'probe_r1/out/FIELDS.npz');projections=load(D/'probe_r1/out/PROJECTIONS.npz')
    failed=D/'focused_r1/out';replay=read(failed/'REPLAY.json');inputs=load(failed/'REFUSAL_INPUTS.npz')
    assert sha(failed/'REFUSAL_INPUTS.npz')==replay['failed_inputs_sha256']
    assert sha(failed/'INITIAL_METADATA.json')==replay['initial_metadata_sha256']
    assert sha(D/'probe_r2/out/REFUSAL.json')==replay['source_refusal_sha256']
    assert read(failed/'REFUSAL.json')==read(D/'probe_r2/out/REFUSAL.json')
    fixed=old['authored_fixed']|old['context_fixed'];ports=old['outlets'];shape=ports.shape;h,w=shape
    geometry={k[9:]:v for k,v in inputs.items() if k.startswith('geometry_')}
    def upward(value):
        out=np.asarray(value,np.float32)
        return np.where(out.astype(float)<value,np.nextafter(out,np.float32(np.inf)),out)
    def downward(value):
        out=np.asarray(value,np.float32)
        return np.where(out.astype(float)>value,np.nextafter(out,np.float32(-np.inf)),out)
    def mapping(v):
        origin,ref,floor,ceiling,pl,ph,lo,hi,result,r,d,guidance=[v[k] for k in ('origin','original_request','floor','ceiling','physical_lower','physical_upper','error_lower','error_upper','proposal','proposal_receiver','proposal_drop','guidance')]
        assert all(x.shape==shape and np.isfinite(x).all() for x in (origin,ref,floor,ceiling,pl,ph,lo,hi,result,d,guidance))
        assert np.all(pl<=lo) and np.all(hi<=ph) and np.all(lo<=floor) and np.all(floor<=ceiling) and np.all(ceiling<=hi)
        for x in (floor,ceiling,guidance,result):assert np.array_equal(x[fixed],origin[fixed])
        width=ph.astype(float)-pl;fraction=np.clip(np.divide(ref.astype(float)-pl,width,out=np.zeros(shape),where=width>0),0,1)
        expected=np.clip((floor.astype(float)+(ceiling.astype(float)-floor)*fraction).astype(np.float32),floor,ceiling)
        expected[fixed]=origin[fixed];assert np.array_equal(guidance,expected)
        assert np.all(result>=lo) and np.all(result<=hi)
        rr=r.ravel();dd=d.ravel();ids=np.flatnonzero(rr>=0);parents=rr[ids];dy=parents//w-ids//w;dx=parents%w-ids%w
        assert np.array_equal(rr<0,ports.ravel()) and np.all(np.maximum(abs(dy),abs(dx))==1)
        g=[np.asarray(geometry[k],float).ravel()[ids] for k in ('gyy','gxy','gyx','gxx')]
        length=np.hypot(dy*g[0]+dx*g[2],dy*g[1]+dx*g[3])*1000
        fall=origin.ravel()[ids].astype(float)-origin.ravel()[parents]
        required=np.where(fall>0,np.minimum(.005*length,.5*fall),.005*length)
        np.testing.assert_allclose(dd[ids],required,rtol=2*np.finfo(np.float32).eps,atol=1e-11)
        assert np.all(result.ravel()[ids].astype(float)-result.ravel()[parents]>=dd[ids])
        reached=ports.ravel().copy()
        for node in np.argsort(result.ravel()):
            if rr[node]>=0:reached[node]=reached[rr[node]]
        assert reached.all()
        # Independent Bellman certificate across every allowed neighbor.
        best=np.full(shape,np.inf);best[ports]=lo[ports]
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if not(dy or dx):continue
                s=(slice(max(0,-dy),min(h,h-dy)),slice(max(0,-dx),min(w,w-dx)))
                t=(slice(max(0,dy),min(h,h+dy)),slice(max(0,dx),min(w,w+dx)))
                g=[np.asarray(geometry[k],float)[s] for k in ('gyy','gxy','gyx','gxx')]
                length=np.hypot(dy*g[0]+dx*g[2],dy*g[1]+dx*g[3])*1000
                fall=origin[s].astype(float)-origin[t]
                drop=np.where(fall>0,np.minimum(.005*length,.5*fall),.005*length)
                candidate=upward(np.maximum(lo[s].astype(float),floor[t].astype(float)+drop))
                bad=candidate.astype(float)-floor[t]<drop
                while bad.any():
                    candidate[bad]=np.nextafter(candidate[bad],np.float32(np.inf));bad=candidate.astype(float)-floor[t]<drop
                candidate=np.where((candidate<=hi[s])&~ports[s],candidate,np.inf)
                best[s]=np.minimum(best[s],candidate)
        assert np.array_equal(best,floor),int(np.count_nonzero(best!=floor))
        return dict(cells=result.size,edges=len(ids),drained_cells=int(reached.sum()),bellman_all_neighbors_exact=True,mapping_exact=True,
            original_maximum_error_m=float(abs(result.astype(float)-ref).max()),original_sse=float(np.sum((result.astype(float)-ref)**2)))
    mapped={}
    for name in ('initial','final'):
        mapped[name]=mapping({k[len(name)+1:]:v for k,v in projections.items() if k.startswith(name+'_')})
        meta=report['generation']['initial_witness' if name=='initial' else 'witness']
        assert mapped[name]['original_maximum_error_m']==meta['headroom_original_maximum_error_m']
        assert mapped[name]['original_sse']==meta['headroom_original_sse']
    initial={k[8:]:v for k,v in inputs.items() if k.startswith('initial_')}
    mapped['strict_initial']=mapping(initial)
    assert np.array_equal(inputs['origin'],initial['proposal'])
    assert np.all(initial['proposal']>=inputs['lookahead_initial_lower']) and np.all(initial['proposal']<=inputs['lookahead_initial_upper'])
    strictmeta=read(failed/'INITIAL_METADATA.json')
    assert mapped['strict_initial']['original_maximum_error_m']==strictmeta['frozen_reference_maximum_error_m']
    # Reproduce only the existing projector's current-request cap; no new proposal.
    prior=dc.project_requested(inputs['origin'],inputs['desired'],fixed,ports,geometry,down_m=inputs['down_m'],up_m=inputs['up_m'],minimum_grade=.005,selection='bounded_tree_l2',path_guidance='ceiling_guided')
    currentcap=prior[5]['maximum_request_error_m'];historicalcap=oldreport['generation']['witness']['maximum_request_error_m']
    origin=inputs['origin'];wish=inputs['desired'].astype(np.float32).copy();wish[fixed]=origin[fixed]
    ref=inputs['reference'];assert np.array_equal(ref,old['requested_carved_m'])
    pl=upward(origin.astype(float)-inputs['down_m']);ph=downward(origin.astype(float)+inputs['up_m']);pl[fixed]=ph[fixed]=origin[fixed]
    lows=np.stack([pl.astype(float),ref.astype(float)-historicalcap,wish.astype(float)-currentcap,inputs['obligation_lower']])
    highs=np.stack([ph.astype(float),ref.astype(float)+historicalcap,wish.astype(float)+currentcap,inputs['obligation_upper']])
    low=lows.max(axis=0);high=highs.min(axis=0);lo=upward(low);hi=downward(high);bad=lo>hi
    assert int(bad.sum())==12
    names=['current_physical','historical_reference','current_request','immutable_final_box'];rows=[]
    for y,x in np.argwhere(bad):
        rows.append(dict(y=int(y),x=int(x),fixed=bool(fixed[y,x]),lower={k:float(lows[i,y,x]) for i,k in enumerate(names)},
            upper={k:float(highs[i,y,x]) for i,k in enumerate(names)},lower_winners=[names[i] for i in np.flatnonzero(lows[:,y,x]==low[y,x])],
            upper_winners=[names[i] for i in np.flatnonzero(highs[:,y,x]==high[y,x])],continuous_gap_m=float(low[y,x]-high[y,x]),
            rounded_gap_m=float(lo[y,x])-float(hi[y,x])))
    # A subset feasibility certificate is diagnostic only, never selected terrain.
    subsetlow=lows[[0,1,3]].max(axis=0);subsethigh=highs[[0,1,3]].min(axis=0);slo=upward(subsetlow);shi=downward(subsethigh)
    subset=dict(removed_constraint='additional current-request error box only; no adoption or permission to remove it',empty_intervals=int(np.sum(slo>shi)))
    if np.all(slo<=shi):
        vectors=tuple(np.asarray(geometry[k],float).ravel() for k in ('gyy','gxy','gyx','gxx'))
        floor,r,order,drop=dc._interval_flood(origin.ravel(),slo.ravel(),shi.ravel(),ports.ravel(),vectors,h,w,.005)
        subset.update(reachable_cells=len(order),total_cells=origin.size,feasible=len(order)==origin.size)
        np.savez_compressed(a.out/'SUBSET_CERTIFICATE.npz',floor=floor.reshape(shape),receiver=r.reshape(shape),drop=drop.reshape(shape),lower=slo,upper=shi)
        subset['certificate_sha256']=sha(a.out/'SUBSET_CERTIFICATE.npz')
    historical_error=float(abs(new['height_m'].astype(float)-ref).max())
    assert historical_error==report['frozen_reference_checks']['historical_cut_error_m'] and historical_error>historicalcap
    save(a.out/'VERIFY.json',dict(passed=True,production_adoption=False,source_report_sha256=sha(D/'probe_r1/out/REPORT.json'),
        source_projections_sha256=sha(D/'probe_r1/out/PROJECTIONS.npz'),refusal_inputs_sha256=sha(failed/'REFUSAL_INPUTS.npz'),
        replay_owner_state=read(D/'focused_r1_owner.result.json')['state'],orphan_arrays_independently_checked=True,mappings=mapped,
        frozen_final_error_m=historical_error,frozen_final_error_cap_m=historicalcap,frozen_final_error_pass=False,
        current_request_cap_m=currentcap,empty_intervals=int(bad.sum()),continuous_conflicts=int(np.sum(low>high)),conflicts=rows,
        subset_feasibility=subset,strict_initial_backward_obligations_pass=True,original_controls_limits_ranges_unchanged=True))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
