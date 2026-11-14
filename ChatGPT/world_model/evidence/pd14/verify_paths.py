"""Independent exhaustive readback of small transformed analytical fixtures.

REUSE CHECK: tests/test_requested_construction.py uses a synchronous exhaustive
least-level oracle; tests/test_witness_construction.py walks strict D8 descent.
Reapply those mathematical checks to saved data without importing the producer
or the diagnosis worker. Verify transformed geometry and every saved solution.
"""
import argparse,hashlib,json,math,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
try:
    import numpy as np
    reportp=D/'diagnosis_r1/out/REPORT.json';report=read(reportp)
    assert report['passed']
    path=D/'diagnosis_r1/out/ARRAYS.npz'
    assert sha(path)==report['arrays_sha256'] and path.stat().st_size==report['arrays_bytes']
    for rel,digest in report['source_sha256'].items():assert sha(a.root/rel)==digest,rel
    with np.load(path,allow_pickle=False) as source:arrays={k:source[k] for k in source.files}
    assert len(arrays)==report['array_fields'] and sum(v.nbytes for v in arrays.values())==report['raw_array_bytes']
    for k,v in arrays.items():assert not v.dtype.hasobject and np.isfinite(v).all(),k
    directions=[(dy,dx) for dy in (-1,0,1) for dx in (-1,0,1) if dy or dx]
    def mapped(field,ids):
        out=np.empty_like(field);out.ravel()[ids.ravel()]=field.ravel();return out
    def mapped_receiver(rec,ids):
        r=rec.ravel();out=np.full(r.shape,-1,np.int32);edge=r>=0
        out[ids.ravel()[edge]]=ids.ravel()[r[edge]];return out.reshape(rec.shape)
    def edges(base,ports,g,grade):
        h,w=base.shape;ii=[];jj=[];dd=[]
        for y in range(h):
            for x in range(w):
                if ports[y,x]:continue
                for dy,dx in directions:
                    yy,xx=y+dy,x+dx
                    if not(0<=yy<h and 0<=xx<w):continue
                    length=math.hypot(dy*g['gyy'][y,x]+dx*g['gyx'][y,x],dy*g['gxy'][y,x]+dx*g['gxx'][y,x])*1000
                    fall=float(base[y,x])-float(base[yy,xx]);drop=grade*length
                    if fall>0:drop=min(drop,.5*fall)
                    ii.append(y*w+x);jj.append(yy*w+xx);dd.append(drop)
        return np.array(ii,int),np.array(jj,int),np.array(dd,float)
    def extension(parent,drop):
        exact=parent.astype(float)+drop;value=exact.astype(np.float32)
        value=np.where(value.astype(float)<exact,np.nextafter(value,np.float32(np.inf)),value)
        return np.where(value<=parent,np.nextafter(parent,np.float32(np.inf)),value)
    fixtures={f['key']:f for f in report['fixtures']};assert len(fixtures)==2
    oracles={};fixture_counts={};expected_edges={}
    for name,f in fixtures.items():
        base=arrays[f['base_key']];fixed=arrays[f['fixed_key']];ports=arrays[f['ports_key']]
        g={k:arrays[v] for k,v in f['geometry_keys'].items()};n=base.size
        assert base.dtype==np.float32 and fixed.dtype==ports.dtype==np.dtype(bool)
        y,x=np.mgrid[:base.shape[0],:base.shape[1]];side=base.shape[0]
        assert base.shape in ((9,9),(33,33)) and f['grade']==.005
        expected_fixed=np.ones(base.shape,bool);expected_fixed[1:-1,1:-1]=False
        expected_ports=np.zeros(base.shape,bool);expected_ports[-1,:]=True;expected_ports[:,-1]=True
        np.testing.assert_array_equal(fixed,expected_fixed);np.testing.assert_array_equal(ports,expected_ports)
        if side==9:
            expected_base=(100.+2*(8-x)+.25*(8-y)).astype(np.float32)
            expected_request=expected_base.copy();expected_request[1:-1,1:-1]=100.+.5*(8-y[1:-1,1:-1])+2*abs(x[1:-1,1:-1]-4)
            assert f['down_m']==3. and f['up_m']==0.;east=.025
        else:
            expected_base=(100.+.02*(32-y)+.01*(32-x)+2*np.sin(2*np.pi*x/32)).astype(np.float32)
            expected_request=expected_base.copy();expected_request[16,8]=np.float32(float(expected_base[16,8])+100.)
            assert f['down_m']==f['up_m']==4.;east=.05
        np.testing.assert_array_equal(base,expected_base);np.testing.assert_array_equal(arrays[f['request_key']],expected_request)
        for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=east).items():np.testing.assert_array_equal(g[k],np.full(base.shape,v))
        rawlo=base.astype(float)-f['down_m'];rawhi=base.astype(float)+f['up_m']
        rawlo[fixed]=rawhi[fixed]=base[fixed]
        np.testing.assert_array_equal(rawlo,arrays[f['raw_lower_key']]);np.testing.assert_array_equal(rawhi,arrays[f['raw_upper_key']])
        lo=rawlo.astype(np.float32);hi=rawhi.astype(np.float32)
        lo=np.where(lo.astype(float)<rawlo,np.nextafter(lo,np.float32(np.inf)),lo)
        hi=np.where(hi.astype(float)>rawhi,np.nextafter(hi,np.float32(-np.inf)),hi)
        np.testing.assert_array_equal(lo,arrays[f['rounded_lower_key']]);np.testing.assert_array_equal(hi,arrays[f['rounded_upper_key']])
        ii,jj,dd=edges(base,ports,g,f['grade']);expected_edges[name]={(int(i),int(j)):float(d) for i,j,d in zip(ii,jj,dd)}
        values=np.full(n,np.inf,np.float32);values[ports.ravel()]=lo.ravel()[ports.ravel()]
        for iteration in range(n):
            previous=values.copy();finite=np.isfinite(previous[jj]);ci,cj,cd=ii[finite],jj[finite],dd[finite]
            candidate=np.maximum(lo.ravel()[ci],extension(previous[cj],cd));ok=candidate<=hi.ravel()[ci]
            np.minimum.at(values,ci[ok],candidate[ok])
            if np.array_equal(values,previous):break
        else:raise AssertionError('Exhaustive least-level oracle did not converge')
        assert np.isfinite(values).all();oracles[name]=values.reshape(base.shape)
        extended=np.maximum(lo.ravel()[ii],extension(values[jj],dd))
        admissible=(extended==values[ii])&(extended<=hi.ravel()[ii])
        choices=np.bincount(ii[admissible],minlength=n)
        assert np.all(choices[~ports.ravel()]>=1)
        fixture_counts[name]=dict(cells=n,oracle_iterations=iteration+1,
            admissible_parent_choices=int(admissible.sum()),nonports=int((~ports).sum()),
            cells_with_alternative_parents=int(np.count_nonzero(choices>1)),
            extra_equal_level_parent_choices=int(admissible.sum()-(~ports).sum()))
        f['_parents']={(int(i),int(j)) for i,j in zip(ii[admissible],jj[admissible])}
        f['_parent_counts']=choices.reshape(base.shape)
        enumeration=f['certificate_parent_enumeration'];offsets=arrays[enumeration['parent_offsets_key']]
        parents=arrays[enumeration['parent_ids_key']];parent_drop=arrays[enumeration['parent_drop_key']]
        assert offsets.shape==(n+1,) and offsets[0]==0 and offsets[-1]==len(parents)==len(parent_drop)
        np.testing.assert_array_equal(np.diff(offsets),choices)
        np.testing.assert_array_equal(arrays[enumeration['parent_count_key']],choices.reshape(base.shape))
        np.testing.assert_array_equal(arrays[enumeration['minimum_extension_key']],values.reshape(base.shape))
        saved_pairs=set()
        for child in range(n):
            for index in range(int(offsets[child]),int(offsets[child+1])):
                parent=int(parents[index]);pair=(child,parent);assert pair not in saved_pairs;saved_pairs.add(pair)
                np.testing.assert_allclose(parent_drop[index],expected_edges[name][pair],rtol=2e-14,atol=0.)
                assert arrays[enumeration['parent_extension_key']][index]==values[child]
        assert saved_pairs==f['_parents']
        assert enumeration['equal_level_parent_choices']==fixture_counts[name]['admissible_parent_choices']
        assert enumeration['alternative_parent_choices']==fixture_counts[name]['extra_equal_level_parent_choices']
        assert enumeration['cells_with_multiple_equal_level_parents']==fixture_counts[name]['cells_with_alternative_parents']
    transforms={t['key']:t for t in report['transforms']};assert len(transforms)==16
    for t in transforms.values():
        f=fixtures[t['fixture']];base=arrays[f['base_key']];h,w=base.shape;n=base.size
        ids=arrays[t['id_map_key']];expected=np.rot90(np.arange(n).reshape(base.shape),t['k'])
        if t['reflect']:expected=np.fliplr(expected)
        np.testing.assert_array_equal(ids,expected)
        g={k:arrays[v] for k,v in f['geometry_keys'].items()};ng={k:arrays[v] for k,v in t['geometry_keys'].items()}
        for y in range(ids.shape[0]):
            for x in range(ids.shape[1]):
                oy,ox=divmod(int(ids[y,x]),w)
                for dy,dx in directions:
                    yy,xx=y+dy,x+dx
                    if not(0<=yy<ids.shape[0] and 0<=xx<ids.shape[1]):continue
                    py,px=divmod(int(ids[yy,xx]),w);dy0,dx0=py-oy,px-ox
                    old=np.array([dy0*g['gyy'][oy,ox]+dx0*g['gyx'][oy,ox],dy0*g['gxy'][oy,ox]+dx0*g['gxx'][oy,ox]])
                    new=np.array([dy*ng['gyy'][y,x]+dx*ng['gyx'][y,x],dy*ng['gxy'][y,x]+dx*ng['gxx'][y,x]])
                    np.testing.assert_allclose(new,old,rtol=0.,atol=1e-15)
        ck=t['certificate_keys'];tk=t['certificate_transformed_keys']
        order=arrays[ck['order']];local_order=arrays[tk['order']]
        np.testing.assert_array_equal(np.sort(order),np.arange(n));np.testing.assert_array_equal(order,ids.ravel()[local_order])
        for field in ('level','drop'):np.testing.assert_array_equal(arrays[ck[field]],mapped(arrays[tk[field]],ids))
        np.testing.assert_array_equal(arrays[ck['receiver']],mapped_receiver(arrays[tk['receiver']],ids))
        np.testing.assert_array_equal(arrays[ck['level']],oracles[t['fixture']])
        assert t['certificate_level_difference_cells']==0 and t['maximum_certificate_level_difference_m']==0
        original_t=next(v for v in transforms.values() if v['fixture']==t['fixture'] and v['k']==0 and not v['reflect'])
        original_receiver=arrays[original_t['certificate_keys']['receiver']]
        assert t['certificate_receiver_change_cells']==int(np.count_nonzero(arrays[ck['receiver']]!=original_receiver))
        receiver=arrays[ck['receiver']].ravel();level=arrays[ck['level']].ravel();drop=arrays[ck['drop']].ravel();ports=arrays[f['ports_key']].ravel()
        assert np.array_equal(receiver<0,ports)
        positions=np.empty(n,int);positions[order]=np.arange(n)
        for i in np.flatnonzero(~ports):
            j=int(receiver[i]);assert (int(i),j) in f['_parents']
            assert positions[i]<positions[j]
            np.testing.assert_allclose(drop[i],expected_edges[t['fixture']][(int(i),j)],rtol=2e-14,atol=0.)
            assert float(level[i])-float(level[j])>=drop[i]>0
    cases={c['id']:c for c in report['cases']};assert len(cases)==32
    recomputed={};nulls=0;edges_checked=0
    for case_id,c in cases.items():
        f=fixtures[c['fixture']];base=arrays[f['base_key']];fixed=arrays[f['fixed_key']];ports=arrays[f['ports_key']]
        t=transforms[c['transform_key']];ids=arrays[t['id_map_key']];keys=c['keys'];tk=c['transformed_keys']
        for field in ('height','lower','upper','drop'):np.testing.assert_array_equal(arrays[keys[field]],mapped(arrays[tk[field]],ids))
        np.testing.assert_array_equal(arrays[keys['receiver']],mapped_receiver(arrays[tk['receiver']],ids))
        z=arrays[keys['height']];lo=arrays[keys['lower']];hi=arrays[keys['upper']];r=arrays[keys['receiver']].ravel();d=arrays[keys['drop']].ravel()
        assert z.dtype==np.float32 and z.shape==base.shape and np.all(lo<=z) and np.all(z<=hi)
        assert np.all(lo.astype(float)>=arrays[f['raw_lower_key']]) and np.all(hi.astype(float)<=arrays[f['raw_upper_key']])
        np.testing.assert_array_equal(z[fixed],base[fixed]);np.testing.assert_array_equal(lo[fixed],base[fixed]);np.testing.assert_array_equal(hi[fixed],base[fixed])
        assert np.array_equal(r<0,ports.ravel()) and np.all(d[ports.ravel()]==0)
        for i in np.flatnonzero(~ports.ravel()):
            j=int(r[i]);assert (int(i),j) in expected_edges[c['fixture']]
            np.testing.assert_allclose(d[i],expected_edges[c['fixture']][(int(i),j)],rtol=2e-14,atol=0.)
            assert float(z.ravel()[i])-float(z.ravel()[j])>=d[i]>0;edges_checked+=1
        # Independent ascending-height port reachability, not the stored order.
        reached=ports.ravel().copy()
        for i in np.argsort(z.ravel()):
            if r[i]>=0:reached[i]=reached[r[i]]
        assert reached.all()
        wish=base.copy() if c['request_kind']=='null' else arrays[f['request_key']].astype(np.float32).copy()
        wish[fixed]=base[fixed]
        if c['request_kind']=='null':np.testing.assert_array_equal(z,base);nulls+=1
        diff=z.astype(float)-wish.astype(float)
        recomputed[case_id]=dict(sse=float(np.sum(diff**2)),mean_bias_m=float(diff.mean()),maximum_request_error_m=float(np.max(abs(diff))))
    assert nulls==16
    for case_id,c in cases.items():
        group=[v for v in cases.values() if v['fixture']==c['fixture'] and v['request_kind']==c['request_kind']]
        base_case=next(v for v in group if v['k']==0 and not v['reflect'])
        z=arrays[c['keys']['height']];ref=arrays[base_case['keys']['height']]
        r=arrays[c['keys']['receiver']];rr=arrays[base_case['keys']['receiver']];w=z.shape[1]
        values=recomputed[case_id];values.update(height_difference_cells=int(np.count_nonzero(z!=ref)),
            maximum_height_difference_m=float(np.max(abs(z.astype(float)-ref.astype(float)))),receiver_change_cells=int(np.count_nonzero(r!=rr)))
        bins={str(d):0 for d in directions}
        for i in np.flatnonzero(r.ravel()>=0):
            i=int(i)
            j=int(r.ravel()[i]);bins[str((j//w-i//w,j%w-i%w))]+=1
        values['direction_counts']=bins
        for key,v in values.items():
            recorded=c['stats'][key]
            if isinstance(v,float):np.testing.assert_allclose(v,recorded,rtol=1e-12,atol=1e-12)
            else:assert v==recorded,(case_id,key,v,recorded)
    expected_pairs=set()
    for better,b in cases.items():
        for worse,c in cases.items():
            if b['fixture']!=c['fixture'] or b['request_kind']!=c['request_kind']:continue
            bs,cs=recomputed[better],recomputed[worse]
            if bs['sse']<cs['sse'] and bs['maximum_request_error_m']<=cs['maximum_request_error_m']:
                expected_pairs.add((b['fixture'],better,worse))
    actual_pairs={(v['fixture'],v['better_case'],v['worse_case']) for v in report['avoidability_witnesses']}
    assert actual_pairs==expected_pairs
    assert report['all_raw_certificate_levels_coordinate_invariant'] and report['all_nulls_bit_exact']
    assert report['cases_with_height_differences']==sum(v['height_difference_cells']>0 for v in recomputed.values())
    assert report['cases_with_receiver_differences']==sum(v['receiver_change_cells']>0 for v in recomputed.values())
    for rel,digest in report['source_sha256'].items():assert sha(a.root/rel)==digest,rel
    result=dict(passed=True,report_sha256=sha(reportp),arrays_sha256=sha(path),fixtures=fixture_counts,
        cases_checked=len(cases),transforms_checked=len(transforms),nulls_bit_exact=nulls,witness_edges_checked=edges_checked,
        all_raw_flood_levels_match_exhaustive_oracle=True,all_geometry_steps_transformed_exactly=True,
        avoidability_pairs_verified=len(expected_pairs),recomputed_case_stats=recomputed,
        scientific_acceptance=False,real_terrain_generated=False,production_change=False)
    target=a.out/'VERIFY.json';target.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');assert read(target)==result
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
