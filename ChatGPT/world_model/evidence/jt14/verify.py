"""Independent original-law, complete-route and reference-error verification."""
import argparse,hashlib,json,math,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from world_model.district_descriptors_v5 import generated_metric_summary
    from cearoi_metric_v1 import RADIUS_KM
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    source=read(D/'probe_r1/out/REPORT.json');z=load(D/'probe_r1/out/PAIRED.npz');assert sha(D/'probe_r1/out/PAIRED.npz')==source['arrays_sha256']
    er=read(D/'focused_r2/out/REPORT.json');ends=load(D/'focused_r2/out/ENDPOINTS.npz');assert sha(D/'focused_r2/out/ENDPOINTS.npz')==er['arrays_sha256']
    cfg=read(D.parent/'bf14/baseline_r1/out/CONFIG.json');old=load(D.parent/'cg14/probe_r3/out/FIELDS.npz');saved=load(D.parent/'hg14/focused_r1/out/REFUSAL_INPUTS.npz')
    assert sha(D.parent/'cg14/probe_r3/out/FIELDS.npz')==source['original_fields_sha256']
    assert sha(D.parent/'hg14/focused_r1/out/REFUSAL_INPUTS.npz')==source['failed_inputs_sha256']
    assert np.array_equal(z['cut'],old['initial_m'].astype(float)-old['height_m']) and np.all(z['cut']>=0) and np.all(z['cut']<=z['budget'])
    fixed=z['fixed'];ports=z['ports'];base=z['base'];cut=z['cut'];mask=z['mask'];h,w=shape=base.shape;yy,xx=np.indices(shape)
    assert np.array_equal(fixed,old['authored_fixed']|old['context_fixed']) and np.array_equal(ports,old['outlets']) and np.array_equal(base,old['baseline_m'])
    expected=(base.astype(float)+old['requested_initial_delta_m']).astype(np.float32);expected[fixed]=base[fixed]
    assert np.array_equal(z['initial_reference'],expected) and np.array_equal(z['final_reference'],old['requested_carved_m'])
    geometry={k[9:]:v for k,v in saved.items() if k.startswith('geometry_')};g=tuple(np.asarray(geometry[k],float) for k in ('gyy','gxy','gyx','gxx'))
    frame=cfg['frame'];north=2*math.pi*float(RADIUS_KM)*1000/360*frame['dlat_deg'];east=2*math.pi*float(RADIUS_KM)*1000/360*frame['dlon_deg']*np.cos(np.radians(frame['lat_n']-(yy+.5)*frame['dlat_deg']))
    np.testing.assert_allclose(g[0]*1000,north,rtol=2*np.finfo(np.float32).eps,atol=1e-10);np.testing.assert_allclose(g[3]*1000,east,rtol=2*np.finfo(np.float32).eps,atol=1e-10)
    assert not g[1].any() and not g[2].any();grade=cfg['construction']['minimum_grade']
    directions=[(y,x) for y in (-1,0,1) for x in (-1,0,1) if y or x]
    def up(v):
        out=np.asarray(v,np.float32);return np.where(out.astype(float)<v,np.nextafter(out,np.float32(np.inf)),out)
    def down(v):
        out=np.asarray(v,np.float32);return np.where(out.astype(float)>v,np.nextafter(out,np.float32(-np.inf)),out)
    lo=up(np.maximum(z['initial_lower']-cut,z['final_reference'].astype(float)-source['final_cap_m']));hi=down(np.minimum(z['initial_upper']-cut,z['final_reference'].astype(float)+source['final_cap_m']));lo[fixed]=hi[fixed]=base[fixed]
    assert np.array_equal(lo,z['lower']) and np.array_equal(hi,z['upper'])
    # Complete all-neighbor Bellman equality independently proves the shared least field.
    floor=z['floor'];best=np.full(shape,np.inf);best[ports]=lo[ports]
    for dy,dx in directions:
        s=(slice(max(0,-dy),min(h,h-dy)),slice(max(0,-dx),min(w,w-dx)));t=(slice(max(0,dy),min(h,h+dy)),slice(max(0,dx),min(w,w+dx)))
        length=np.hypot(dy*g[0][s]+dx*g[2][s],dy*g[1][s]+dx*g[3][s])*1000;target=grade*length
        basefall=base[s].astype(float)-base[t];di=np.where(basefall>0,np.minimum(target,.5*basefall),target);dc=cut[s]-cut[t];joint=np.maximum(di-dc,np.minimum(target,dc));assert np.all(joint>0)
        candidate=up(np.maximum(lo[s].astype(float),floor[t].astype(float)+joint));bad=candidate.astype(float)-floor[t]<joint
        while bad.any():candidate[bad]=np.nextafter(candidate[bad],np.float32(np.inf));bad=candidate.astype(float)-floor[t]<joint
        candidate=np.where((candidate<=hi[s])&~ports[s],candidate,np.inf);best[s]=np.minimum(best[s],candidate)
    assert np.array_equal(best,floor) and np.isfinite(floor).all()
    receiver=z['selected_receiver'].ravel();ids=np.flatnonzero(receiver>=0);parents=receiver[ids];dy=parents//w-ids//w;dx=parents%w-ids%w
    assert np.array_equal(receiver<0,ports.ravel()) and np.all(np.maximum(abs(dy),abs(dx))==1)
    length=np.hypot(dy*g[0].ravel()[ids]+dx*g[2].ravel()[ids],dy*g[1].ravel()[ids]+dx*g[3].ravel()[ids])*1000;target=grade*length
    bf=base.ravel()[ids].astype(float)-base.ravel()[parents];di=np.where(bf>0,np.minimum(target,.5*bf),target)
    ci=cut.ravel()[ids]-cut.ravel()[parents];joint=np.maximum(di-ci,np.minimum(target,ci));np.testing.assert_array_equal(joint,z['selected_drop'].ravel()[ids])
    def reaches(height,r):
        reached=ports.ravel().copy();flat=height.ravel()
        for node in np.argsort(flat):
            if r[node]>=0:
                assert flat[node]>flat[r[node]];reached[node]=reached[r[node]]
        assert reached.all();return int(reached.sum())
    def raw(height):
        r=np.full(shape,-1,np.int32);best=np.zeros(shape);height=height.astype(float)
        for dy,dx in directions:
            s=(slice(max(0,-dy),min(h,h-dy)),slice(max(0,-dx),min(w,w-dx)));t=(slice(max(0,dy),min(h,h+dy)),slice(max(0,dx),min(w,w+dx)))
            length=np.hypot(dy*g[0][s]+dx*g[2][s],dy*g[1][s]+dx*g[3][s])*1000;slope=(height[s]-height[t])/length
            change=(slope>best[s])&~ports[s];r[s][change]=((yy[s]+dy)*w+xx[s]+dx)[change];best[s][change]=slope[change]
        assert np.array_equal(r<0,ports);reaches(height,r.ravel());return r
    results={}
    for name,initial,final in [('combined',z['selected_initial'],z['selected_final']),('initial',ends['initial_initial'],ends['initial_final']),('final',ends['final_initial'],ends['final_final'])]:
        assert np.array_equal(initial.astype(float)-final,cut) and np.array_equal(initial[fixed],base[fixed]) and np.array_equal(final[fixed],base[fixed])
        assert np.all(initial>=z['initial_lower']) and np.all(initial<=z['initial_upper']) and np.all(final>=lo) and np.all(final<=hi)
        ifall=initial.ravel()[ids].astype(float)-initial.ravel()[parents];ffall=final.ravel()[ids].astype(float)-final.ravel()[parents]
        df=np.where(ifall>0,np.minimum(target,.5*ifall),target)
        assert np.all(ifall>=di) and np.all(ffall>=df) and np.all(ffall>=joint)
        ir,fr=reaches(initial,receiver),reaches(final,receiver);raw(initial);rawfinal=raw(final)
        ie=dict(maximum_m=float(abs(initial.astype(float)-z['initial_reference']).max()),sse=float(np.sum((initial.astype(float)-z['initial_reference'])**2)))
        fe=dict(maximum_m=float(abs(final.astype(float)-z['final_reference']).max()),sse=float(np.sum((final.astype(float)-z['final_reference'])**2)))
        expected=source if name=='combined' else er['endpoints'][name];assert ie==expected['initial_error'] and fe==expected['final_error']
        assert ie['maximum_m']<=source['initial_cap_m'] and fe['maximum_m']<=source['final_cap_m']
        measured=generated_metric_summary(final,mask,frame);assert measured==(source['diagnostics']['phases']['final']['measurements'] if name=='combined' else er['endpoints'][name]['measurements'])
        interior=np.zeros(shape,bool);interior[1:-1,1:-1]=mask[1:-1,1:-1]&mask[:-2,1:-1]&mask[2:,1:-1]&mask[1:-1,:-2]&mask[1:-1,2:]
        gy,gx=np.gradient(np.where(mask,final,np.nan).astype(float));slope=np.degrees(np.arctan(np.hypot(gy/north,gx/east)))
        # Referee uses complete 3x3 support; enforce the identical complete stencil.
        for sy,sx in directions:interior[1:-1,1:-1]&=mask[1+sy:h-1+sy,1+sx:w-1+sx]
        np.testing.assert_allclose(np.quantile(slope[interior],[.5,.9]),[measured['metrics']['slope_p50_deg'],measured['metrics']['slope_p90_deg']],rtol=2*np.finfo(np.float32).eps,atol=1e-10)
        results[name]=dict(initial_error=ie,final_error=fe,initial_reached=ir,final_reached=fr,original_stage_laws_pass=True,exact_incision=True,metrics=measured['metrics'])
    # A simple independently computed lower bound over the selected closed box.
    relaxed=np.clip(z['final_reference'],z['selected_lower'],z['selected_upper']);lower_bound=float(np.sum((relaxed.astype(float)-z['final_reference'])**2))
    assert lower_bound<=results['final']['final_error']['sse']
    save(a.out/'VERIFY.json',dict(passed=True,all_neighbor_bellman_exact=True,all_cells=base.size,all_witness_edges=len(ids),fixed_cells=int(fixed.sum()),results=results,
        final_sse_closed_box_lower_bound=lower_bound,old_final_sse=source['old_final_error']['sse'],lower_bound_exceeds_old_final_sse=lower_bound>source['old_final_error']['sse'],
        source_report_sha256=sha(D/'probe_r1/out/REPORT.json'),source_arrays_sha256=sha(D/'probe_r1/out/PAIRED.npz'),endpoint_report_sha256=sha(D/'focused_r2/out/REPORT.json'),
        endpoint_arrays_sha256=sha(D/'focused_r2/out/ENDPOINTS.npz'),scientific_acceptance=False,production_adoption=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
