"""Adapt br14 saved-field verification to separate requested-path forests."""
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parents[3]
s=(R/'ChatGPT/world_model/evidence/br14/verify_saved_v2.py').read_text(encoding='utf-8')
s=s.replace('ChatGPT/world_model/evidence/LP_R04_20261025/dcr12/candidate_r6/out','ChatGPT/world_model/evidence/br14/candidate_r1/out')
start=s.index('    np.testing.assert_array_equal(baseline_rec,')
end=s.index('    stages={};receivers={};accumulations={}',start)
s=s[:start]+'''    assert profile['metric_frame']==old['profile']['metric_frame']
    assert report['generation']['targets']==old['generation']['targets']
    np.testing.assert_array_equal(v['requested_initial_delta_m'],ov['requested_initial_delta_m'])
    witness_checks={}
    for name,field,origin,prefix in (('initial',v['initial_m'],base,'initial_'),('final',v['height_m'],v['initial_m'],'')):
        rec=v[prefix+'witness_receiver'].ravel();drop=v[prefix+'witness_drop_m'].ravel()
        assert np.all((rec<0)==ports.ravel()) and np.all((rec>=-1)&(rec<n))
        edge=rec>=0;ids=np.flatnonzero(edge);ry,rx=np.divmod(rec[edge],W)
        dr=ry-yy.ravel()[edge];dc=rx-xx.ravel()[edge]
        assert np.all(np.maximum(abs(dr),abs(dc))==1)
        length=np.hypot(dr*dy,dc*dx.ravel()[edge])
        fall=origin.ravel()[edge].astype(float)-origin.ravel()[rec[edge]]
        expected=np.where(fall>0,np.minimum(.005*length,.5*fall),.005*length)
        np.testing.assert_allclose(expected,drop[edge],rtol=2e-14,atol=0.)
        assert np.all(field.ravel()[edge].astype(float)-field.ravel()[rec[edge]]>=drop[edge])
        witness_checks[name]=dict(edges=int(edge.sum()),uphill_in_origin=int(np.sum(fall<=0)))
''' +s[end:]
s=s.replace("rec=routing(z,old_square=name=='prior_final')","rec=routing(z)")
s=s.replace("acc=np.full(n,.0025) if name=='prior_final' else area.ravel().copy()","acc=area.ravel().copy()")
s=s.replace("L=50*np.hypot(dr[node],dc[node]) if name=='prior_final' else math.hypot(dr[node]*dy,dc[node]*dx.ravel()[node])","L=math.hypot(dr[node]*dy,dc[node]*dx.ravel()[node])")
s=s.replace("        if name in ('initial','final'):\n            assert np.all(z.ravel()[edge].astype(float)-z.ravel()[baseline_rec[edge]]>=expected)\n",'')
s=s.replace("witness_edges=int(edge.sum()),stage_routing=stages", "witness_checks=witness_checks,identical_requested_initialization=True,stage_routing=stages")
s=s.replace("'Prior v136 uses square geometry/noise, new v142 uses a spherical chart: matching seed does not make requested noise fields identical.',","'Prior v142 and new v143 use identical requested initialization; later requested cuts can differ because initialization changes.',")
s=s.replace("    np.testing.assert_array_equal(receivers['final'],v['receiver'].ravel())", """    np.testing.assert_array_equal(receivers['final'],v['receiver'].ravel())
    for source,target in profile['required_connections']:
        cursor=source;seen=set()
        while cursor>=0 and cursor!=target and cursor not in seen:
            seen.add(cursor);cursor=int(receivers['final'][cursor])
        assert cursor==target
""")
dest=D/'verify_saved.py';assert not dest.exists();dest.write_text(s,encoding='utf-8')
