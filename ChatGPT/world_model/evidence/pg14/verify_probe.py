"""Independent saved-field constraints and routing; no producer routing calls.

The physical descriptor readback intentionally uses the same pinned referee.
Independent spherical slopes and direct haversine control distances supplement
that shared measurement path. Temporary arrays are bounded to 257-square fields.
"""
import argparse,hashlib,json,math,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
read=lambda path:json.loads(path.read_text(encoding='utf-8-sig'))
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
try:
    import numpy as np
    from cearoi_metric_v1 import RADIUS_KM
    from world_model.district_descriptors_v5 import generated_metric_summary
    D=Path(__file__).resolve().parent;source=D/'probe_r3/out';report=read(source/'REPORT.json')
    archive=source/'ARRAYS.npz';assert report['passed'] and sha(archive)==report['arrays_sha256']
    assert sha(D/'prototype.py')==report['prototype_sha256']
    profile_path=a.root/'ChatGPT/world_model/evidence/il14/preflight_r1/out/PROFILE.json'
    assert sha(profile_path)==report['source_profile_sha256'];profile=read(profile_path)
    descriptor_path=a.root/profile['inputs']['measurements']['path']
    assert sha(descriptor_path)==report['descriptor_source_sha256']==profile['inputs']['measurements']['sha256']
    descriptors=read(descriptor_path);metric_names=('slope_p50_deg','slope_p90_deg','relief_1km_mw_m','structure_hurst')
    ranges={key:[min(v['conditioning_ranges'][key]['observed_range'][0] for v in descriptors['sources'].values() if v['core_role']),
                 max(v['conditioning_ranges'][key]['observed_range'][1] for v in descriptors['sources'].values() if v['core_role'])] for key in metric_names}
    directions=[(dy,dx) for dy in (-1,0,1) for dx in (-1,0,1) if dy or dx]
    def counts(receiver,shape,mask=None):
        ids=np.flatnonzero((receiver.ravel()>=0)&(np.ones(receiver.size,bool) if mask is None else mask.ravel()))
        parent=receiver.ravel()[ids];dy=parent//shape[1]-ids//shape[1];dx=parent%shape[1]-ids%shape[1]
        return {str(d):int(np.sum((dy==d[0])&(dx==d[1]))) for d in directions}
    def witness(origin,height,ports,receiver,drops,geometry,grade):
        flat=height.ravel();r=receiver.ravel();d=drops.ravel();n=flat.size;w=height.shape[1]
        assert r.dtype.kind=='i' and np.all((r>=-1)&(r<n))
        assert np.array_equal(r<0,ports.ravel()) and np.all(d[r<0]==0)
        ids=np.flatnonzero(r>=0);parent=r[ids];dy=parent//w-ids//w;dx=parent%w-ids%w
        assert np.all(np.maximum(abs(dy),abs(dx))==1)
        gyy,gxy,gyx,gxx=[np.broadcast_to(geometry[k],height.shape).ravel()[ids] for k in ('gyy','gxy','gyx','gxx')]
        length=np.hypot(dy*gyy+dx*gyx,dy*gxy+dx*gxx)*1000.
        fall=origin.ravel()[ids].astype(float)-origin.ravel()[parent]
        expected=np.where(fall>0,np.minimum(grade*length,.5*fall),grade*length)
        # Production stores metric vectors as float32. The independent
        # spherical reconstruction stays float64; bound that representation
        # difference by two float32 relative ulps, not a changed height budget.
        np.testing.assert_allclose(d[ids],expected,rtol=2*np.finfo(np.float32).eps,atol=1e-11)
        assert np.all(d[ids]>0) and np.all(flat[ids].astype(float)-flat[parent]>=d[ids])
        reached=ports.ravel().copy()
        for node in np.argsort(flat):
            if r[node]>=0:reached[node]=reached[r[node]]
        assert reached.all()
        return dict(edges=len(ids),reached_cells=int(reached.sum()),
                    adaptive_edges=int(np.count_nonzero(d[ids]<grade*length)),minimum_grade=float(np.min(d[ids]/length)))
    def raw_routes(height,ports,geometry):
        h,w=height.shape;z=height.astype(float);receiver=np.full(height.shape,-1,np.int32);best=np.zeros(height.shape)
        for dy,dx in directions:
            ys=slice(max(0,-dy),min(h,h-dy));xs=slice(max(0,-dx),min(w,w-dx))
            ps=(slice(max(0,dy),min(h,h+dy)),slice(max(0,dx),min(w,w+dx)))
            g=[np.broadcast_to(geometry[k],height.shape)[ys,xs] for k in ('gyy','gxy','gyx','gxx')]
            length=np.hypot(dy*g[0]+dx*g[2],dy*g[1]+dx*g[3])*1000.
            slope=(z[ys,xs]-z[ps])/length;take=(slope>best[ys,xs])&~ports[ys,xs]
            yy,xx=np.mgrid[max(0,-dy):min(h,h-dy),max(0,-dx):min(w,w-dx)]
            receiver[ys,xs][take]=((yy+dy)*w+xx+dx)[take];best[ys,xs][take]=slope[take]
        assert np.array_equal(receiver<0,ports)
        reached=ports.ravel().copy();r=receiver.ravel()
        for node in np.argsort(z.ravel()):
            if r[node]>=0:reached[node]=reached[r[node]]
        assert reached.all();return receiver
    analytical=[];components=[]
    with np.load(archive,allow_pickle=False) as data:
        assert all(np.isfinite(data[key]).all() for key in data.files)
        assert len(report['cases'])==14 and len(report['component'])==2
        for case in report['cases']:
            key=case['id'];get=lambda name:data[key+'_'+name]
            z,height,fixed,ports=[get(k) for k in ('origin','height','fixed','ports')]
            g={k:get(k) for k in ('gyy','gxy','gyx','gxx')};wish=np.where(fixed,z,get('request'))
            assert np.array_equal(height[fixed],z[fixed])
            assert np.all(height>=get('raw_lower')) and np.all(height<=get('raw_upper'))
            assert np.all(height>=get('lower')) and np.all(height<=get('upper'))
            check=witness(z,height,ports,get('receiver'),get('drop'),g,.005)
            raw_routes(height,ports,g)
            assert counts(get('receiver'),z.shape)==case['direction_counts']
            sse=float(np.sum((height.astype(float)-wish)**2));assert sse==case['sse']
            assert int(np.count_nonzero(height!=z))==case['changed_cells']
            if '_null_' in key:assert np.array_equal(height,wish)
            if key=='outlier_guided':
                clipped=np.clip(wish,get('raw_lower'),get('raw_upper')).astype(np.float32);clipped[fixed]=z[fixed]
                assert np.array_equal(height,clipped) and sse==9216. and case['changed_cells']==1
            analytical.append(dict(id=key,sse=sse,**check))
        for case in report['component']:
            key=case['id'];get=lambda name:data[key+'_'+name];frame=case['frame'];shape=(frame['H'],frame['W'])
            assert case['seed']==profile['seed'] and case['taper_m']==profile['context_taper_m']
            assert case['construction']=={k:v for k,v in profile['connectivity'].items() if k!='method'}
            assert case['targets']==report['component'][0]['targets']
            z,height,initial,carved=[get(k) for k in ('baseline','height','initial_m','carved_m')]
            authored,context,ports,support=[get(k) for k in ('authored','context','ports','support')];fixed=authored|context
            assert shape==z.shape==(257,257) and np.array_equal(height,carved)
            radius_m=float(RADIUS_KM)*1000.;km_per_degree=2*math.pi*radius_m/360000.
            yy,xx=np.indices(shape);lat=np.radians(frame['lat_n']-(yy+.5)*frame['dlat_deg'])
            lon=np.radians(frame['lon_w']+(xx+.5)*frame['dlon_deg']);north_m=km_per_degree*1000.*frame['dlat_deg']
            east_m=km_per_degree*1000.*frame['dlon_deg']*np.cos(lat)
            g=dict(gyy=np.full(shape,north_m/1000.),gxy=np.zeros(shape),gyx=np.zeros(shape),gxx=east_m/1000.)
            fixed_lat,fixed_lon=lat[fixed],lon[fixed];distance=np.empty(z.size)
            for start in range(0,z.size,256):
                la=lat.ravel()[start:start+256,None];lo=lon.ravel()[start:start+256,None]
                hav=np.sin((la-fixed_lat)/2)**2+np.cos(la)*np.cos(fixed_lat)*np.sin((lo-fixed_lon)/2)**2
                distance[start:start+len(la)]=2*radius_m*np.arcsin(np.sqrt(np.clip(hav,0,1))).min(axis=1)
            distance=distance.reshape(shape);assert np.array_equal(support,distance>=case['taper_m'])
            taper=np.clip(distance/case['taper_m'],0,1);taper=taper*taper*(3-2*taper)
            init_budget=case['construction']['max_initial_adjustment_m']*taper
            cut_budget=min(.55*case['targets']['relief_1km_mw_m'],case['construction']['max_cut_m'])*taper
            assert np.all(abs(initial.astype(float)-z)<=init_budget+1e-8)
            assert np.all(height<=initial) and np.all(initial.astype(float)-height<=cut_budget+1e-8)
            assert np.all(initial>=get('initial_lower_m')) and np.all(initial<=get('initial_upper_m'))
            assert np.all(height>=get('feasibility_floor_m')) and np.all(height<=get('cut_upper_m'))
            assert not get('conditioning_delta_m').any()
            stages=[]
            for origin,field,rec,drop in [(z,initial,'initial_witness_receiver','initial_witness_drop_m'),
                                          (initial,height,'witness_receiver','witness_drop_m')]:
                assert np.array_equal(field[fixed],z[fixed])
                stages.append(witness(origin,field,ports,get(rec),get(drop),g,case['construction']['minimum_grade']))
                raw_routes(field,ports,g)
            raw=raw_routes(height,ports,g);base_raw=raw_routes(z,ports,g)
            measured=generated_metric_summary(height,support,frame);assert measured==case['measurements']
            inner=np.zeros(shape,bool);inside=np.ones((shape[0]-2,shape[1]-2),bool)
            for dy in (-1,0,1):
                for dx in (-1,0,1):inside&=support[1+dy:shape[0]-1+dy,1+dx:shape[1]-1+dx]
            inner[1:-1,1:-1]=inside;gy,gx=np.gradient(np.where(support,height,np.nan).astype(float))
            slope=np.degrees(np.arctan(np.hypot(gy/north_m,gx/east_m)))[inner]
            np.testing.assert_allclose([np.quantile(slope,.5),np.quantile(slope,.9)],
                [measured['metrics']['slope_p50_deg'],measured['metrics']['slope_p90_deg']],rtol=2*np.finfo(np.float32).eps,atol=1e-10)
            for metric in metric_names:
                row=case['morphology_gate']['comparisons'][metric]
                assert row['bounds']==ranges[metric] and row['value']==measured['metrics'][metric]
                assert row['inside']==(ranges[metric][0]<=row['value']<=ranges[metric][1])
            assert case['morphology_gate']['passed'] and measured['complete_contributor_support']
            same=np.count_nonzero((raw==base_raw)&support)
            components.append(dict(id=key,cells=z.size,fixed_cells=int(fixed.sum()),stages=stages,
                independent_slope_quantiles=True,independent_haversine_budgets=True,
                metrics={k:measured['metrics'][k] for k in metric_names},morphology_ranges_met=True,
                final_direction_counts=counts(raw,shape,support),baseline_direction_counts=counts(base_raw,shape,support),
                baseline_receiver_agreement=float(same/int(support.sum()))))
        for name in ('outlier','outlier_null','flat_noise','flat_null','tilted_noise','tilted_null','fixed_anchor_cut'):
            rows={v['id']:v for v in analytical};assert rows[name+'_guided']['sse']<=rows[name+'_prior']['sse']
        for field in ('baseline','authored','context','ports','support','requested_initial_delta_m'):
            assert np.array_equal(data['prior_'+field],data['guided_'+field])
    result=dict(passed=True,arrays_sha256=sha(archive),report_sha256=sha(source/'REPORT.json'),analytical=analytical,
        components=components,scientific_acceptance=False,real_terrain_attempt=False,
        shared_referee='district_descriptors_v5.generated_metric_summary, intentionally reused; slope and support separately checked',
        referee_sha256=sha(a.root/'ChatGPT/world_model/district_descriptors_v5.py'),
        world_metric_constants_sha256=sha(a.root/'v3_new_world/modeling/scripts/cearoi_metric_v1.py'),
        limitations=['Prototype accepted-forest adaptive-edge/grade/pooling metadata copied prior values; reconstructed values above are authoritative for these checks.',
                    'Both temporary components meet ranges; this fixture does not reproduce or repair the real inland morphology failure.',
                    'Direction counts are diagnostics, not a newly invented acceptance threshold.'])
    (a.out/'VERIFY.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
