"""Independent full-grid refusal certificates and original identity checks.

REUSE CHECK: jt14/verify.py supplies the full-neighbor slicing convention and
jt14/check_identity.py the independent adjacency closure. Neither reroutes or
fits a field here. This verifier adds original per-stage and all-path bounds.
"""
import argparse,hashlib,json,math,sys,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from cearoi_metric_v1 import RADIUS_KM
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    report=read(D/'probe_r1/out/REPORT.json');assert report['passed'] and sha(D/'probe_r1/out/PROPOSALS.npz')==report['arrays_sha256']
    for rel,digest in report['sources'].items():assert sha(a.root/rel)==digest,rel
    z=load(D/'probe_r1/out/PROPOSALS.npz');prior=load(D.parent/'jt14/probe_r1/out/PAIRED.npz');old=load(D.parent/'cg14/probe_r3/out/FIELDS.npz')
    saved=load(D.parent/'hg14/focused_r1/out/REFUSAL_INPUTS.npz');cfg=read(D.parent/'bf14/baseline_r1/out/CONFIG.json')
    base,cut,ports,fixed=(prior[k] for k in ('base','cut','ports','fixed'));h,w=shape=base.shape;grade=cfg['construction']['minimum_grade'];yy,xx=np.indices(shape)
    assert np.array_equal(cut,old['initial_m'].astype(float)-old['height_m']) and np.all(cut>=0) and np.all(cut<=prior['budget'])
    ir,fr=prior['initial_reference'],prior['final_reference'];expected=(base.astype(float)+old['requested_initial_delta_m']).astype(np.float32);expected[fixed]=base[fixed]
    assert np.array_equal(ir,expected) and np.array_equal(fr,old['requested_carved_m'])
    g=[np.asarray(saved['geometry_'+k],float) for k in ('gyy','gxy','gyx','gxx')];frame=cfg['frame']
    north=2*math.pi*float(RADIUS_KM)*1000/360*frame['dlat_deg'];east=2*math.pi*float(RADIUS_KM)*1000/360*frame['dlon_deg']*np.cos(np.radians(frame['lat_n']-(yy+.5)*frame['dlat_deg']))
    np.testing.assert_allclose(g[0]*1000,north,rtol=2*np.finfo(np.float32).eps,atol=1e-10);np.testing.assert_allclose(g[3]*1000,east,rtol=2*np.finfo(np.float32).eps,atol=1e-10)
    assert not g[1].any() and not g[2].any()
    def inward(v,up):
        result=np.asarray(v,np.float32);bad=result.astype(float)<v if up else result.astype(float)>v
        return np.where(bad,np.nextafter(result,np.float32(np.inf if up else -np.inf)),result)
    def sse(z,ref):return math.fsum(((z.astype(float)-ref)**2).ravel())
    old_sse={'initial':sse(old['initial_m'],ir),'final':sse(old['height_m'],fr)}
    def lower_bounds(lo,hi):
        return {'initial':sse(np.clip(ir.astype(float),lo.astype(float)+cut,hi.astype(float)+cut),ir),'final':sse(np.clip(fr.astype(float),lo,hi),fr)}
    def bellman(floor,guide,upper,r,drops):
        best=np.full(shape,np.inf);best[ports]=guide[ports]
        for dy,dx in [(dy,dx) for dy in (-1,0,1) for dx in (-1,0,1) if dy or dx]:
            s=(slice(max(0,-dy),min(h,h-dy)),slice(max(0,-dx),min(w,w-dx)));t=(slice(max(0,dy),min(h,h+dy)),slice(max(0,dx),min(w,w+dx)))
            length=np.hypot(dy*g[0][s]+dx*g[2][s],dy*g[1][s]+dx*g[3][s])*1000;target=grade*length;bf=base[s].astype(float)-base[t]
            di=np.where(bf>0,np.minimum(target,.5*bf),target);delta=cut[s]-cut[t];joint=np.maximum(di-delta,np.minimum(target,delta));assert np.all(joint>0)
            finite=np.isfinite(floor[t]);parent=np.where(finite,floor[t],0).astype(float)
            candidate=inward(np.maximum(guide[s].astype(float),parent+joint),True);bad=candidate.astype(float)-parent<joint
            while bad.any():candidate[bad]=np.nextafter(candidate[bad],np.float32(np.inf));bad=candidate.astype(float)-parent<joint
            candidate=np.where(finite&(candidate<=upper[s])&~ports[s],candidate,np.inf);best[s]=np.minimum(best[s],candidate)
        assert np.array_equal(best,floor)
        flat=floor.ravel();rr=r.ravel();dd=drops.ravel();ids=np.flatnonzero(rr>=0);pa=rr[ids]
        assert np.all(np.maximum(abs(pa//w-ids//w),abs(pa%w-ids%w))==1)
        dy,dx=pa//w-ids//w,pa%w-ids%w;length=np.hypot(dy*g[0].ravel()[ids]+dx*g[2].ravel()[ids],dy*g[1].ravel()[ids]+dx*g[3].ravel()[ids])*1000
        target=grade*length;bf=base.ravel()[ids].astype(float)-base.ravel()[pa];di=np.where(bf>0,np.minimum(target,.5*bf),target);delta=cut.ravel()[ids]-cut.ravel()[pa]
        assert np.array_equal(dd[ids],np.maximum(di-delta,np.minimum(target,delta)))
        assert np.all(flat[ids].astype(float)-flat[pa]>=dd[ids]) and np.all(dd[ids]>0)
        reaches=ports.ravel().copy()
        for i in np.argsort(flat,kind='stable'):
            if rr[i]>=0:reaches[i]=reaches[rr[i]]
        assert np.array_equal(reaches,np.isfinite(flat));return int(reaches.sum())
    def close(lo,hi,r,drops):
        rr=r.ravel();dd=drops.ravel();children=[[] for _ in rr];order=[]
        for i,parent in enumerate(rr):
            if parent<0:order.append(i)
            else:children[parent].append(i)
        for parent in order:order.extend(children[parent])
        assert len(order)==len(rr) and len(set(order))==len(rr)
        lo=lo.ravel().copy();hi=hi.ravel().copy()
        for child in reversed(order):
            parent=rr[child]
            if parent<0:continue
            value=np.float32(float(hi[child])-dd[child])
            while float(hi[child])-float(value)<dd[child]:value=np.nextafter(value,np.float32(-np.inf))
            hi[parent]=min(hi[parent],value)
        for parent in order:
            for child in children[parent]:
                value=np.float32(float(lo[parent])+dd[child])
                while float(value)-float(lo[parent])<dd[child]:value=np.nextafter(value,np.float32(np.inf))
                lo[child]=max(lo[child],value)
        return lo.reshape(shape),hi.reshape(shape)
    results={}
    for mode in ('pointwise','prior_pair_guided'):
        get=lambda k:z[mode+'_'+k];row=report['proposals'][mode]
        if mode=='pointwise':
            ei=abs(old['initial_m'].astype(float)-ir);ef=abs(old['height_m'].astype(float)-fr)
            lo=inward(np.maximum.reduce([prior['lower'].astype(float),ir.astype(float)-ei-cut,fr.astype(float)-ef]),True)
            hi=inward(np.minimum.reduce([prior['upper'].astype(float),ir.astype(float)+ei-cut,fr.astype(float)+ef]),False);guide=lo
            assert np.all(old['height_m']>=lo)&np.all(old['height_m']<=hi)
        else:lo,hi=prior['lower'],prior['upper'];guide=np.clip(old['height_m'],lo,prior['selected_upper'])
        assert np.array_equal(lo,get('lower')) and np.array_equal(hi,get('upper')) and np.array_equal(guide,get('guide'))
        assert np.array_equal(lo[fixed],base[fixed]) and np.array_equal(hi[fixed],base[fixed])
        complete=bellman(get('floor'),guide,hi,get('receiver'),get('drop'));assert complete==row['complete_cells']
        result=dict(complete_cells=complete,blocked_cells=base.size-complete,all_neighbor_bellman_exact=True,controls_exact=True)
        if mode=='prior_pair_guided':
            cl,ch=close(lo,hi,get('receiver'),get('drop'));assert np.array_equal(cl,get('closed_lower')) and np.array_equal(ch,get('closed_upper'))
            lb=lower_bounds(cl,ch)
            for k in lb:assert abs(lb[k]-row['sse_lower_bounds'][k])<1e-6
            assert lb['final']>old_sse['final'];result.update(exact_independent_closure=True,sse_lower_bounds=lb,final_excess=lb['final']-old_sse['final'])
        assert not row['selected'] and not row['accepted_errors'] and not row['morphology_repair'];results[mode]=result
    # Existing all-path least field is necessary for EVERY fixed-incision common tree.
    bellman(prior['floor'],prior['lower'],prior['upper'],prior['floor_receiver'],prior['floor_drop'])
    global_lb=lower_bounds(prior['floor'],prior['upper']);violations=[k for k in global_lb if global_lb[k]>old_sse[k]]
    count_below=int(np.count_nonzero(old['height_m']<prior['floor']))
    save(a.out/'VERIFY.json',dict(passed=True,cells=base.size,fixed_cells=int(fixed.sum()),proposals=results,old_sse_fsum=old_sse,
        all_shared_tree_sse_lower_bounds=global_lb,all_shared_tree_excluded_stages=violations,old_final_below_joint_floor_cells=count_below,
        scope='Fixed retained incision, common original-law forest, original boxes, represented final heights only. Does not exclude coupled separate forests or variable incision.',
        report_sha256=sha(D/'probe_r1/out/REPORT.json'),arrays_sha256=sha(D/'probe_r1/out/PROPOSALS.npz'),prototype_sha256=sha(D/'error_paths.py'),
        no_selected_pair=True,production_adoption=False,scientific_acceptance=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
