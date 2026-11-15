"""Independent saved-operation, metric, route and bound-source checks."""
import argparse,hashlib,json,math,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from world_model.district_descriptors_v5 import generated_metric_summary
    from cearoi_metric_v1 import RADIUS_KM
    S=D/'diagnose_r1/out';report=read(S/'REPORT.json');assert report['passed']
    assert sha(S/'ARRAYS.npz')==report['arrays_sha256']
    C=D.parent/'cg14/probe_r3/out';B=D.parent/'bf14/baseline_r1/out';config=read(B/'CONFIG.json')
    assert sha(C/'REPORT.json')==report['source_report_sha256'] and sha(C/'FIELDS.npz')==report['source_fields_sha256']
    with np.load(S/'ARRAYS.npz',allow_pickle=False) as f:data={k:f[k] for k in f.files}
    with np.load(C/'FIELDS.npz',allow_pickle=False) as f:old={k:f[k] for k in f.files}
    base=old['baseline_m'];fixed=old['authored_fixed']|old['context_fixed'];ports=old['outlets'];mask=old['measurement_mask']
    h,w=shape=base.shape;n=base.size;frame=config['frame'];y,x=np.indices(shape)
    north=2*np.pi*float(RADIUS_KM)*frame['dlat_deg']/360.
    east=2*np.pi*float(RADIUS_KM)*frame['dlon_deg']/360.*np.cos(np.deg2rad(frame['lat_n']-(y+.5)*frame['dlat_deg']))
    # The production route uses stored float32 km vectors. Physical slope
    # checks additionally use the independent float64 spherical distances.
    north32=float(np.float32(north));east32=east.astype(np.float32).astype(float)
    north_stored_m=float(np.float32(north32)*np.float32(1000.));east_stored_m=(east32.astype(np.float32)*np.float32(1000.)).astype(float)
    dirs=[(dy,dx) for dy in (-1,0,1) for dx in (-1,0,1) if dy or dx]
    def routes(z):
        r=np.full(shape,-1,np.int32);best=np.zeros(shape);runner=np.zeros(shape)
        for dy,dx in dirs:
            sl=(slice(max(0,-dy),min(h,h-dy)),slice(max(0,-dx),min(w,w-dx)))
            other=(slice(max(0,dy),min(h,h+dy)),slice(max(0,dx),min(w,w+dx)))
            gradient=(z[sl].astype(float)-z[other])/(np.hypot(dy*north32,dx*east32[sl])*1000.)
            take=(gradient>best[sl])&~ports[sl]
            runner[sl]=np.where(take,best[sl],np.maximum(runner[sl],gradient))
            r[sl][take]=((y[sl][take]+dy)*w+x[sl][take]+dx);best[sl][take]=gradient[take]
        return r,best-runner
    def lengths(z,r):
        out=np.zeros(n);rr=r.ravel()
        for node in np.argsort(z.ravel(),kind='stable'):
            parent=rr[node]
            if parent<0 or not mask.ravel()[node] or not mask.ravel()[parent]:continue
            dy,dx=parent//w-node//w,parent%w-node%w
            step=math.hypot(dy*north32,dx*east32.ravel()[node])*1000.
            further=rr[parent]
            same=further>=0 and mask.ravel()[further] and (further//w-parent//w,further%w-parent%w)==(dy,dx)
            out[node]=step+(out[parent] if same else 0.)
        return out
    inner=np.zeros(shape,bool);inner[1:-1,1:-1]=np.logical_and.reduce([mask[1+dy:h-1+dy,1+dx:w-1+dx] for dy,dx in [(a,b) for a in (-1,0,1) for b in (-1,0,1)]])
    raw={};grad={};slopes={};phases={}
    for name,record in report['measurements'].items():
        z=data[name+'_height'];assert z.shape==shape and np.isfinite(z).all()
        measured=generated_metric_summary(z,mask,frame);assert measured==record['measurements']
        gy,gx=np.gradient(z.astype(float));gy/=north_stored_m;gx/=east_stored_m
        slope=np.degrees(np.arctan(np.hypot(gy,gx)));grad[name]=(gy,gx);slopes[name]=slope
        np.testing.assert_allclose(np.quantile(slope[inner],[.5,.9]),[measured['metrics']['slope_p50_deg'],measured['metrics']['slope_p90_deg']],rtol=2*np.finfo(np.float32).eps,atol=1e-10)
        py,px=np.gradient(z.astype(float));physical=np.degrees(np.arctan(np.hypot(py/(north*1000),px/(east*1000))))
        np.testing.assert_allclose(np.quantile(physical[inner],[.5,.9]),np.quantile(slope[inner],[.5,.9]),rtol=2*np.finfo(np.float32).eps,atol=1e-10)
        receiver,margin=routes(z);assert np.array_equal(receiver,data[name+'_raw_receiver'])
        raw[name]=receiver;ids=np.flatnonzero(mask.ravel()&(receiver.ravel()>=0));ids=ids[mask.ravel()[receiver.ravel()[ids]]]
        parent=receiver.ravel()[ids];dy=parent//w-ids//w;dx=parent%w-ids%w
        counts={str(d):int(np.sum((dy==d[0])&(dx==d[1]))) for d in dirs}
        assert counts==record['raw_routes']['direction_counts']
        length=lengths(z,receiver);positive=length[length>0]
        np.testing.assert_allclose(np.quantile(positive,[.5,.9,.99,1]),list(record['raw_routes']['run_length_m'].values()),rtol=1e-12,atol=1e-8)
        phases[name]=dict(metrics={k:measured['metrics'][k] for k in config['ranges']},raw_routes_verified=True)
    for row in report['transitions']:
        before,after=row['before'],row['after'];gy,gx=grad[before];ay,ax=grad[after];dy,dx=ay-gy,ax-gx
        for key,value in [('mean_gradient_energy_before',np.mean((gy*gy+gx*gx)[inner])),('mean_gradient_energy_after',np.mean((ay*ay+ax*ax)[inner])),
                          ('paired_cross_term',2*np.mean((gy*dy+gx*dx)[inner])),('change_energy',np.mean((dy*dy+dx*dx)[inner]))]:
            assert np.isclose(row[key],value,rtol=1e-12,atol=1e-16),(before,after,key)
    assert np.array_equal(data['init_realized_height'],old['initial_m']) and np.array_equal(data['cut_realized_height'],old['height_m'])
    assert np.array_equal(data['cut_request_height'],old['requested_carved_m']) and np.array_equal(data['pass2_capped_height'],old['requested_carved_m'])
    assert np.array_equal(data['init_request_height'],np.where(fixed,base,(base.astype(float)+old['requested_initial_delta_m']).astype(np.float32)))
    budget=config['construction']['max_initial_adjustment_m']*data['taper']
    assert np.array_equal(old['initial_m'][fixed],base[fixed]) and np.all(abs(old['initial_m'].astype(float)-base)<=budget)
    final=old['height_m'];cutbudget=np.minimum(.55*config['targets']['relief_1km_mw_m'],config['construction']['max_cut_m'])*data['taper']
    assert np.array_equal(final[fixed],base[fixed]) and np.all(final<=old['initial_m']) and np.all(old['initial_m'].astype(float)-final<=cutbudget)
    # Independently close bounds using scalar rounded endpoint inequalities and
    # an order reconstructed from strictly descending saved heights.
    def upward(value,drop):
        out=np.float32(float(value)+drop)
        while float(out)-float(value)<drop or out<=value:out=np.nextafter(out,np.float32(np.inf))
        return out
    def downward(value,drop):
        out=np.float32(float(value)-drop)
        while float(value)-float(out)<drop or out>=value:out=np.nextafter(out,np.float32(-np.inf))
        return out
    bound_reports={};extra={}
    for prefix,origin,budget,up in [('init',base,budget,budget),('cut',old['initial_m'],cutbudget,np.zeros(shape))]:
        target=data[prefix+'_target'];lo=data[prefix+'_error_lower'].ravel().copy();hi=data[prefix+'_error_upper'].ravel().copy()
        r=data[prefix+'_receiver'].ravel();drop=data[prefix+'_drop'].ravel();height=data[prefix+'_realized_height']
        ids=np.flatnonzero(r>=0);assert np.all(height.ravel()[ids].astype(float)-height.ravel()[r[ids]]>=drop[ids])
        order=np.argsort(-height.ravel(),kind='stable');lower_source=np.arange(n);upper_source=np.arange(n)
        for node in order:
            parent=r[node]
            if parent>=0:
                value=downward(hi[node],drop[node])
                if value<hi[parent]:hi[parent]=value;upper_source[parent]=upper_source[node]
        for node in order[::-1]:
            parent=r[node]
            if parent>=0:
                value=upward(lo[parent],drop[node])
                if value>lo[node]:lo[node]=value;lower_source[node]=lower_source[parent]
        assert np.array_equal(lo.reshape(shape),data[prefix+'_selected_lower']) and np.array_equal(hi.reshape(shape),data[prefix+'_selected_upper'])
        for name,L,U in [('physical',data[prefix+'_physical_lower'],data[prefix+'_physical_upper']),('error',data[prefix+'_error_lower'],data[prefix+'_error_upper']),('interval',lo.reshape(shape),hi.reshape(shape))]:
            assert np.array_equal(np.clip(target,L,U),data[prefix+'_'+name+'_clip_height'])
        physical=np.clip(target,origin.astype(float)-budget,origin.astype(float)+up)
        # Physical endpoint float32 rounding is inward, not nearest.
        for label,bound,exact in [('lower',data[prefix+'_physical_lower'],origin.astype(float)-budget),('upper',data[prefix+'_physical_upper'],origin.astype(float)+up)]:
            expected=exact.astype(np.float32);bad=(expected.astype(float)<exact) if label=='lower' else (expected.astype(float)>exact)
            expected[bad]=np.nextafter(expected[bad],np.float32(np.inf if label=='lower' else -np.inf));expected[fixed]=origin[fixed]
            assert np.array_equal(expected,bound)
        changed_low=mask.ravel()&(target.ravel()<lo);changed_high=mask.ravel()&(target.ravel()>hi)
        rows={}
        for label,selection,origins in [('lower',changed_low,lower_source),('upper',changed_high,upper_source)]:
            starts=origins[selection];unique,count=np.unique(starts,return_counts=True);top=np.argsort(count)[-5:][::-1]
            rows[label]=dict(affected_core_cells=int(selection.sum()),fixed_source_cells=int(fixed.ravel()[starts].sum()),
                context_source_cells=int(old['context_fixed'].ravel()[starts].sum()),authored_source_cells=int(old['authored_fixed'].ravel()[starts].sum()),
                largest_sources=[dict(id=int(unique[i]),cells=int(count[i]),fixed=bool(fixed.ravel()[unique[i]])) for i in top])
        bound_reports[prefix]=rows;extra[prefix+'_lower_source']=lower_source.reshape(shape);extra[prefix+'_upper_source']=upper_source.reshape(shape)
    for row in report['dissections']:
        k=row['pass_id'];get=lambda key:data[f'pass{k}_'+key]
        source=get('input');area=get('network_area');ch=(area/row['threshold_km2']>=1)&~fixed
        assert np.array_equal(ch,get('channel')) and ch.sum()==row['channel_cells']==row['channel_nominal_depth_saturated']
        assert np.all(get('nominal')[ch]==get('depth')[ch])
        rawcut=get('raw_cut');rawheight=source.astype(float)-rawcut;assert np.array_equal(rawheight,data[f'pass{k}_raw_cut_height'])
        r=get('receiver').ravel();ids=np.flatnonzero(r>=0)
        candidate=rawheight.ravel().copy();parent_height=candidate[np.maximum(r,0)]
        limit=np.minimum(np.where(r>=0,parent_height,-1e9)-.1,source.ravel().astype(float))
        changed=(~fixed.ravel())&(rawcut.ravel()>0)&(candidate<limit)
        assert np.array_equal(changed.reshape(shape),get('limiter_changed')) and changed.sum()==row['limiter_changed_cells']
        candidate[changed]=limit[changed];limited=np.minimum(candidate.reshape(shape),source.astype(float)+1e-6).astype(np.float32)
        assert np.array_equal(limited,data[f'pass{k}_receiver_limited_height'])
        capped=np.maximum(limited,(old['initial_m'].astype(float)-get('cumulative_budget')).astype(np.float32));capped[fixed]=base[fixed]
        assert np.array_equal(capped,data[f'pass{k}_capped_height']) and np.count_nonzero(capped!=limited)==row['cumulative_cap_changed_cells']
        for label,z in [('before',rawheight),('after',limited)]:
            fall=z.ravel()[ids].astype(float)-z.ravel()[r[ids]]
            assert row['receiver_edge_signs'][label]==dict(uphill=int(np.sum(fall<0)),flat=int(np.sum(fall==0)),downhill=int(np.sum(fall>0)))
    r=raw['cut_realized'].ravel();length=lengths(final,raw['cut_realized']);np.testing.assert_allclose(length,data['final_run_length_m'].ravel(),rtol=1e-12,atol=1e-8)
    long=(length>=report['long_paths']['threshold_m'])&mask.ravel()&(r>=0);assert np.array_equal(long,data['long_start_mask'].ravel())
    # Union entire straight runs, not just the long-suffix starting cells.
    union=np.zeros(n,bool)
    for start in np.flatnonzero(long):
        node=int(start);parent=int(r[node]);direction=(parent//w-node//w,parent%w-node%w)
        while parent>=0 and mask.ravel()[node] and mask.ravel()[parent] and (parent//w-node//w,parent%w-node%w)==direction:
            if union[node]:break
            union[node]=True;node=parent;parent=int(r[node])
    names=['init_realized','pass1_raw_cut','pass1_receiver_limited','pass1_capped','pass2_raw_cut','pass2_receiver_limited','pass2_capped','cut_realized']
    stable=np.ones(n,bool);entry=np.full(n,-1,np.int8)
    for i in range(7,-1,-1):stable&=raw[names[i]].ravel()==r;entry[stable]=i
    assert np.array_equal(entry.reshape(shape),data['stable_entry'])
    ids=np.flatnonzero(long);expected=report['long_paths']
    assert expected['start_cells']==len(ids)
    assert expected['stable_entry_counts']=={name:int(np.sum(entry[ids]==i)) for i,name in enumerate(names)}
    totalcut=old['initial_m'].ravel().astype(float)-final.ravel()
    def path_counts(selection):
        ids=np.flatnonzero(selection);parents=r[ids];equal=totalcut[ids]==totalcut[parents]
        _,margin=routes(final);narrow=margin.ravel()[ids]
        return dict(edges=len(ids),already_initial=int(np.sum(raw['init_realized'].ravel()[ids]==parents)),equal_cut=int(equal.sum()),
            restored_by_final_projection=int(np.sum((entry[ids]==7)&(raw['init_realized'].ravel()[ids]==parents))),
            stable_entry_counts={name:int(np.sum(entry[ids]==i)) for i,name in enumerate(names)},
            exact_competing_receiver_ties=int(np.sum(narrow==0)),receiver_margin_quantiles=np.quantile(narrow,[0,.5,.9,1]).tolist())
    fullpath=path_counts(union);startpath=path_counts(long)
    assert startpath['already_initial']==expected['final_receiver_already_initial'] and startpath['equal_cut']==expected['equal_cut_edges']
    extra['whole_long_run_union']=union.reshape(shape)
    np.savez_compressed(a.out/'BOUND_SOURCES.npz',**extra)
    for rel,digest in report['code'].items():assert sha(a.root/rel)==digest,rel
    save(a.out/'VERIFY.json',dict(passed=True,source_report_sha256=sha(S/'REPORT.json'),source_arrays_sha256=sha(S/'ARRAYS.npz'),
        original_source_fields_sha256=sha(C/'FIELDS.npz'),verified_phases=phases,independent_bound_sources=bound_reports,
        whole_long_paths=fullpath,long_starts=startpath,bound_sources_sha256=sha(a.out/'BOUND_SOURCES.npz'),
        source_array_fields=len(data),source_array_uncompressed_bytes=sum(v.nbytes for v in data.values()),
        controls_limits_ranges_unchanged=True,scientific_acceptance=False,production_code_changed=False,
        notes=['All metrics use the original referee, with independent spherical slope reconstruction.',
               'Raw routing and run lengths are reconstructed independently of the producer and diagnostic kernel.',
               'Full long-run edge unions supplement suffix-start counts; identity restoration is not proof of unavoidable smoothing.']))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
