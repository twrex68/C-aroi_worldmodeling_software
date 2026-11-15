"""Independently audit all blocked boundaries and shared witness constraints."""
import argparse,hashlib,json,traceback,collections
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    report=read(D/'focused_r1/out/REPORT.json');fields=load(D/'focused_r1/out/DIAGNOSIS.npz');assert sha(D/'focused_r1/out/DIAGNOSIS.npz')==report['arrays_sha256']
    saved=load(D.parent/'hg14/focused_r1/out/REFUSAL_INPUTS.npz');C=D.parent/'cg14/probe_r3/out';old=load(C/'FIELDS.npz');oldreport=read(C/'REPORT.json')
    assert sha(C/'FIELDS.npz')==report['historical_fields_sha256']==oldreport['fields_sha256']
    assert sha(D.parent/'hg14/focused_r1/out/REFUSAL_INPUTS.npz')==report['failed_inputs_sha256']
    shape=saved['origin'].shape;h,w=shape;ports=saved['ports'];fixed=saved['fixed'];g=tuple(np.asarray(saved['geometry_'+k],float) for k in ('gyy','gxy','gyx','gxx'))
    def upward(x):
        out=np.asarray(x,np.float32);return np.where(out.astype(float)<x,np.nextafter(out,np.float32(np.inf)),out)
    def extension(parent,drop):
        out=upward(parent.astype(float)+drop);finite=np.isfinite(parent)
        delta=np.zeros(parent.shape);np.subtract(out.astype(float),parent,out=delta,where=finite)
        bad=finite&(delta<drop)
        while bad.any():
            out[bad]=np.nextafter(out[bad],np.float32(np.inf));np.subtract(out.astype(float),parent,out=delta,where=finite);bad=finite&(delta<drop)
        return out
    directions=[(y,x) for y in (-1,0,1) for x in (-1,0,1) if y or x]
    cases={}
    for box in ('old','new'):
        for origin in ('old','new'):
            name=box+'_box_'+origin+'_drops';level=fields[name+'_level'];r=fields[name+'_receiver'].ravel();drop=fields[name+'_drop'].ravel()
            z=old['initial_m'] if origin=='old' else saved['origin'];lo=fields[box+'_lower'];hi=fields[box+'_upper'];finite=np.isfinite(level)
            best=np.full(shape,np.inf);best[ports]=lo[ports]
            for dy,dx in directions:
                s=(slice(max(0,-dy),min(h,h-dy)),slice(max(0,-dx),min(w,w-dx)));t=(slice(max(0,dy),min(h,h+dy)),slice(max(0,dx),min(w,w+dx)))
                length=np.hypot(dy*g[0][s]+dx*g[2][s],dy*g[1][s]+dx*g[3][s])*1000
                fall=z[s].astype(float)-z[t];need=np.where(fall>0,np.minimum(.005*length,.5*fall),.005*length)
                candidate=np.maximum(lo[s],extension(level[t],need));candidate=np.where(finite[t]&(candidate<=hi[s])&~ports[s],candidate,np.inf)
                best[s]=np.minimum(best[s],candidate)
            assert np.array_equal(best,level)
            ids=np.flatnonzero(r>=0);assert np.all(level.ravel()[ids].astype(float)-level.ravel()[r[ids]]>=drop[ids])
            reached=ports.ravel().copy()
            for node in np.argsort(level.ravel()):
                if r[node]>=0:reached[node]=reached[r[node]]
            assert np.array_equal(reached,finite.ravel())
            assert int(finite.sum())==report['cases'][name]['reachable_cells']
            cases[name]=dict(reachable_cells=int(finite.sum()),blocked_cells=int((~finite).sum()),all_neighbor_bellman_exact=True)
    level=fields['new_box_new_drops_level'];r=fields['new_box_new_drops_receiver'].ravel();lo=fields['new_lower'];hi=fields['new_upper'];z=saved['origin'];blocked=~np.isfinite(level)
    # Independent graph walks, not the worker's scipy component labeller.
    pending=set(np.flatnonzero(blocked.ravel()).tolist());groups=[]
    while pending:
        first=min(pending);pending.remove(first);todo=[first];group={first}
        while todo:
            node=todo.pop();y,x=divmod(node,w)
            for dy,dx in directions:
                yy,xx=y+dy,x+dx;other=yy*w+xx
                if 0<=yy<h and 0<=xx<w and other in pending:pending.remove(other);group.add(other);todo.append(other)
        groups.append(group)
    assert len(groups)==len(report['components'])==139
    for group,row in zip(groups,report['components']):
        assert len(group)==row['cells'];assert {int(fields['blocked_components'].ravel()[v]) for v in group}=={row['id']}
    edge_map={(v['child'],v['parent']):v for v in report['boundary_edges']};assert len(edge_map)==7004
    discovered=set();source=fields['reachable_lower_source'].ravel()
    for child in np.flatnonzero(blocked.ravel()):
        y,x=divmod(int(child),w)
        for dy,dx in directions:
            yy,xx=y+dy,x+dx
            if not(0<=yy<h and 0<=xx<w) or blocked[yy,xx]:continue
            parent=yy*w+xx;key=(int(child),parent);discovered.add(key);row=edge_map[key]
            length=np.hypot(dy*g[0][y,x]+dx*g[2][y,x],dy*g[1][y,x]+dx*g[3][y,x])*1000
            fall=float(z[y,x])-float(z[yy,xx]);d=min(.005*length,.5*fall) if fall>0 else .005*length
            need=max(float(lo[y,x]),float(extension(np.array([level[yy,xx]]),np.array([d]))[0]))
            assert need==row['required'] and float(hi[y,x])==row['upper'] and need-float(hi[y,x])==row['deficit']>0
            assert row['lower_source']==source[parent]
            cursor=parent;steps=0
            while level.ravel()[cursor]!=lo.ravel()[cursor]:
                assert r[cursor]>=0;cursor=int(r[cursor]);steps+=1;assert steps<z.size
            assert cursor==row['lower_source']
    assert discovered==set(edge_map)
    shared=load(D/'probe_r1/out/SHARED.npz');segment=read(D/'probe_r1/out/REPORT.json')
    # The refused output owner is retained. Verify its saved arrays, not its status.
    assert sha(D/'probe_r1/out/SHARED.npz')==segment['shared_sha256']
    assert segment['segment']['continuous_endpoint']==0 and np.array_equal(shared['candidate'],shared['initial'])
    blockers=[];delta=shared['proposal'].astype(float)-shared['initial'];zz=shared['initial'].ravel();ff=shared['final'].ravel();dd=delta.ravel()
    lower=np.maximum(shared['lower'].ravel(),ff);upper=np.minimum(shared['upper'].ravel(),ff+shared['cut'].ravel())
    for kind,slack,velocity,ids in [('initial_or_final_lower',zz.astype(float)-lower,dd,np.arange(zz.size)),('initial_or_cut_upper',upper-zz.astype(float),-dd,np.arange(zz.size))]:
        blockers.extend((kind,int(ids[k])) for k in np.flatnonzero((slack==0)&(velocity<0)))
    ri=shared['ri'].ravel();di=shared['di'].ravel();rf=shared['rf'].ravel();t=shared['target'].ravel();ids=np.flatnonzero(ri>=0);parents=ri[ids]
    blockers.extend(('initial_witness_drop',int(ids[k])) for k in np.flatnonzero((zz[ids].astype(float)-zz[parents]-di[ids]==0)&(dd[ids]-dd[parents]<0)))
    ids=np.flatnonzero(rf>=0);parents=rf[ids];fall=ff[ids].astype(float)-ff[parents];low=fall<t[ids];ids,parents,fall=ids[low],parents[low],fall[low]
    blockers.extend(('final_low_drop_upper_initial_fall',int(ids[k])) for k in np.flatnonzero((2*fall-(zz[ids].astype(float)-zz[parents])==0)&(dd[ids]-dd[parents]>0)))
    assert set(blockers)=={(v['kind'],v['cell']) for v in segment['segment']['limiting']}
    compact_segment=dict(continuous_endpoint=0.,limiting_kinds=dict(collections.Counter(k for k,i in blockers)),zero_step_constraints=len(blockers),
        raw_report_sha256=sha(D/'probe_r1/out/REPORT.json'),raw_report_bytes=(D/'probe_r1/out/REPORT.json').stat().st_size,
        shared_sha256=segment['shared_sha256'],transfer_sha256=segment['transfer_sha256'],owner_state=read(D/'probe_r1_owner.result.json')['state'],orphan_arrays_independently_verified=True)
    transfer=load(D/'probe_r1/out/TRANSFER.npz');assert sha(D/'probe_r1/out/TRANSFER.npz')==segment['transfer_sha256']
    for case in segment['transfers']:
        prefix='low_drop' if case['name']=='low_drop_branch_blocks' else case['name'];get=lambda k:transfer[prefix+'_'+k]
        initial,proposal,final,result=[get(k) for k in ('initial','proposal','final','result')];endpoint=case['expected_endpoint']
        assert np.array_equal(result,(initial.astype(float)+endpoint*(proposal.astype(float)-initial)).astype(np.float32))
        assert np.all(result>=get('lower')) and np.all(result<=get('upper')) and np.all(result>=final) and np.all(result.astype(float)-final<=get('cut'))
        fall=float(result[0,1])-float(result[0,0]);d=min(float(get('target')[0,1]),.5*fall) if fall>0 else float(get('target')[0,1])
        assert float(final[0,1])-float(final[0,0])>=d and fall>=get('drop')[0,1]
    new=load(D/'probe_r2/out/FIELDS.npz');cr=read(D/'probe_r2/out/REPORT.json');cert=load(D/'probe_r2/out/CERTIFICATE.npz')
    assert sha(D/'probe_r2/out/FIELDS.npz')==cr['fields_sha256'] and sha(D/'probe_r2/out/CERTIFICATE.npz')==cr['certificate_sha256']
    matches={k:bool(new[k].dtype==old[k].dtype and np.array_equal(new[k],old[k])) for k in new};assert len(matches)==22 and all(v for k,v in matches.items() if k not in ('initial_lower_m','initial_upper_m'))
    assert np.array_equal(new['initial_lower_m'],cert['corridor_lower']) and np.array_equal(new['initial_upper_m'],cert['corridor_upper'])
    assert cr['diagnostics']==oldreport['diagnostics']
    l,u=cert['corridor_lower'].ravel(),cert['corridor_upper'].ravel();ri=cert['initial_receiver'].ravel();di=cert['initial_drop'].ravel();rf=cert['final_receiver'].ravel();f=cert['old_final'].ravel();z=cert['old_initial'].ravel();target=cert['metric_target'].ravel()
    assert np.all(l<=z) and np.all(z<=u) and np.all(l>=f) and np.all(u.astype(float)-f<=cert['cut'].ravel())
    assert np.all(l>=cert['original_lower'].ravel()) and np.all(u<=cert['original_upper'].ravel())
    ids=np.flatnonzero(ri>=0);assert np.all(l[ids].astype(float)-u[ri[ids]]>=di[ids])
    ids=np.flatnonzero(rf>=0);parents=rf[ids];fall=f[ids].astype(float)-f[parents];small=fall<target[ids];ids,parents,fall=ids[small],parents[small],fall[small]
    assert np.all(l[ids]>u[parents]) and np.all(u[ids].astype(float)-l[parents]<=2*fall)
    assert np.array_equal(np.clip(cert['original_initial_reference'],cert['corridor_lower'],cert['corridor_upper']),new['initial_m'])
    assert np.array_equal(new['initial_m'][fixed],old['baseline_m'][fixed]) and np.array_equal(new['height_m'][fixed],old['baseline_m'][fixed])
    assert np.max(abs(new['initial_m'].astype(float)-cert['original_initial_reference']))==cr['initial_original_max_error_m']<=cr['historical_initial_cap_m']
    assert np.max(abs(new['height_m'].astype(float)-cert['original_final_reference']))==cr['final_original_max_error_m']<=cr['historical_final_cap_m']
    save(a.out/'SEGMENT_COMPACT.json',compact_segment)
    save(a.out/'VERIFY.json',dict(passed=True,diagnosis_report_sha256=sha(D/'focused_r1/out/REPORT.json'),case_certificates=cases,blocked_components=len(groups),
        all_boundary_edges=len(discovered),fixed_blocked=int(fixed[blocked].sum()),core_blocked=int(old['measurement_mask'][blocked].sum()),
        boundary_summary=dict(reference_ceilings=sum(e['upper_is_reference'] for e in edge_map.values()),physical_ceilings=sum(e['upper_is_physical'] for e in edge_map.values()),
            fixed_floor_source_edges=sum(e['source_fixed'] for e in edge_map.values()),min_deficit_m=min(e['deficit'] for e in edge_map.values()),max_deficit_m=max(e['deficit'] for e in edge_map.values())),
        segment=compact_segment,transfer_cases=len(segment['transfers']),corridor_report_sha256=sha(D/'probe_r2/out/REPORT.json'),
        field_matches=matches,initial_bound_fields_match_shared_certificate=True,corridor_all_corner_inequalities=True,original_reference_caps_pass=True,scientific_acceptance=False,production_adoption=False,morphology_repair=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
