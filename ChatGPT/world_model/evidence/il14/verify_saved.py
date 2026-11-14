"""Independent full-frame custody, receiving, interval and descriptor readback.

REUSE CHECK: adapt the successful threshold-limited full-frame verifier at
v3_new_world/modeling/scripts/_scratch/verify_inland_50m_20261112.py and the
two-forest/interval checks in evidence/rr14/verify_saved.py. Never call the
terrain constructor, its interval projection or its descriptor implementation.
Existing compiled Kahn ordering/area accumulation are used only for review
channel masks, after independent raw-edge and reachability checks pass.

L2 comparison: retain ft14/verify_saved_v2.py's independent checks. Accumulate
initial moments in the existing bounded-memory pass and reuse the independent
complete-stencil slope calculation. Saved ft14 summaries supply display-only
comparison values; neither its terrain nor a second candidate is reconstructed.
"""
import argparse,hashlib,json,math,time,traceback,zipfile
from pathlib import Path

p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
D=Path(__file__).resolve().parent
read=lambda path:json.loads(path.read_text(encoding='utf-8-sig'))
def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def save(name,value):
    (a.out/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')

def finite_metadata(value):
    if isinstance(value,dict):
        for child in value.values():finite_metadata(child)
    elif isinstance(value,list):
        for child in value:finite_metadata(child)
    elif type(value) in (int,float):assert math.isfinite(value)

def initial_summary(mean,square,requested_mean,requested_square,cells):
    # Identical population-moment definition to ft14/analyze_morphology.py.
    variance=square-mean*mean;requested_variance=requested_square-requested_mean*requested_mean
    assert variance>=0 and requested_variance>=0 and cells>0
    result=dict(measurement_cells=cells,mean_displacement_m=mean,
        mean_square_displacement_m2=square,demeaned_variance_m2=variance,
        rms_displacement_m=math.sqrt(square),requested_mean_m=requested_mean,
        requested_mean_square_m2=requested_square,requested_variance_m2=requested_variance,
        requested_rms_m=math.sqrt(requested_square))
    finite_metadata(result)
    return result
completed=[];report=dict(passed=False,scientific_acceptance=False,novelty_qualified=False,complete_sea_connection=False)
def progress(message):
    completed.append(message)
    with (a.out/'PROGRESS.txt').open('a',encoding='utf-8') as stream:stream.write(message+'\n');stream.flush()
    print(message,flush=True)

try:
    import numpy as np
    from numpy.lib.stride_tricks import sliding_window_view
    from numba import njit
    from scipy.spatial import cKDTree
    import cearoi_metric_v1 as M
    import cearoi_route_v3 as route
    import cearoi_erosion_v4 as E

    @njit(cache=False)
    def physical_relief(z,mask,dy,dx):
        """Prior independent rectangle-extrema oracle, unchanged mathematics."""
        values=[]
        for y in range(0,z.shape[0],max(1,int(round(250./dy)))):
            ya=y-500/dy;yb=y+500/dy
            if ya<0 or yb>z.shape[0]-1:continue
            yl=int(np.floor(ya));yh=int(np.ceil(yb))
            for x in range(0,z.shape[1],max(1,int(round(250./dx[y])))):
                xa=x-500/dx[y];xb=x+500/dx[y]
                if xa<0 or xb>z.shape[1]-1:continue
                xl=int(np.floor(xa));xh=int(np.ceil(xb));valid=True
                for yy in range(yl,yh+1):
                    for xx in range(xl,xh+1):
                        if not mask[yy,xx]:valid=False
                if not valid:continue
                low=np.inf;high=-np.inf
                for yy in range(int(np.ceil(ya)),int(np.floor(yb))+1):
                    for xx in range(int(np.ceil(xa)),int(np.floor(xb))+1):
                        low=min(low,z[yy,xx]);high=max(high,z[yy,xx])
                for yy in (ya,yb):
                    iy=int(np.floor(yy));fy=yy-iy;ky=min(iy+1,z.shape[0]-1)
                    for xx in range(int(np.ceil(xa)),int(np.floor(xb))+1):
                        value=(1-fy)*z[iy,xx]+fy*z[ky,xx];low=min(low,value);high=max(high,value)
                for xx in (xa,xb):
                    ix=int(np.floor(xx));fx=xx-ix;kx=min(ix+1,z.shape[1]-1)
                    for yy in range(int(np.ceil(ya)),int(np.floor(yb))+1):
                        value=(1-fx)*z[yy,ix]+fx*z[yy,kx];low=min(low,value);high=max(high,value)
                    for yy in (ya,yb):
                        iy=int(np.floor(yy));fy=yy-iy;ky=min(iy+1,z.shape[0]-1)
                        value=(1-fy)*((1-fx)*z[iy,ix]+fx*z[iy,kx])+fy*((1-fx)*z[ky,ix]+fx*z[ky,kx])
                        low=min(low,value);high=max(high,value)
                values.append(high-low)
        return np.asarray(values)

    started=time.perf_counter();candidate=D/'candidate_r1/out';profile_path=D/'preflight_r1/out/PROFILE.json'
    entry=read(candidate/'journal/commit-000001.json');state=read(candidate/'REPORT.json');profile=read(profile_path)
    assert entry['state']==state and state['profile']==profile
    assert profile['schema']=='district-carver-real-unit-v2'
    assert profile['connectivity']['method']=='bounded_l2_witness'
    assert 'v3_new_world/modeling/scripts/l3_plains_stage_v145.py' in profile['code']
    blob=candidate/'journal'/entry['blob']['path'];assert sha(blob)==entry['blob']['sha256']
    assert blob.stat().st_size==entry['blob']['bytes']
    report.update(candidate_report_sha256=sha(candidate/'REPORT.json'),candidate_blob_sha256=entry['blob']['sha256'],profile_sha256=sha(profile_path))
    for rel,digest in profile['code'].items():assert sha(a.root/rel)==digest,rel
    for item in profile['inputs'].values():assert sha(a.root/item['path'])==item['sha256']
    for item in profile['authority'].values():assert sha(a.root/item['path'])==item['sha256']
    request=read(a.root/profile['authority']['request']['path']);interface=read(a.root/request['profile']['path'])
    approval=read(a.root/profile['authority']['approval']['path'])
    assert approval['execution_authorized'] is True and approval['added_terrain_attempts']==1
    assert approval['request']==profile['authority']['request']
    assert request['metric_frame']==profile['metric_frame']
    assert request['recipe']=={key:profile[key] for key in ('seed','context_taper_m','connectivity')}
    for key in ('profile','controls','interface_verification','scalar_measurements','measurement_verification'):
        item=request[key];assert sha(a.root/item['path'])==item['sha256']
    expected={**{key:'float32' for key in ('height_m','baseline_m','initial_m','carved_m','feasibility_floor_m','requested_carved_m','initial_lower_m','initial_upper_m','cut_upper_m')},
        **{key:'bool' for key in ('authored_fixed','context_fixed','outlets','measurement_mask')},
        **{key:'int32' for key in ('receiver','witness_receiver','initial_witness_receiver')},
        **{key:'float64' for key in ('conditioning_delta_m','requested_initial_delta_m','initial_bound_adjustment_m','cut_bound_adjustment_m','witness_drop_m','initial_witness_drop_m')}}
    with zipfile.ZipFile(blob) as archive:
        assert len(archive.infolist())==22 and all(v.compress_type==zipfile.ZIP_STORED for v in archive.infolist())
    with np.load(blob,allow_pickle=False) as saved:
        assert set(saved.files)==set(expected);arr={key:saved[key] for key in saved.files}
    z=arr['height_m'];h,w=z.shape;n=z.size;frame=profile['metric_frame']
    assert (h,w)==(frame['H'],frame['W'])==(4179,2839)
    for key,dtype in expected.items():
        assert arr[key].shape==z.shape and arr[key].dtype==np.dtype(dtype),key
        assert np.isfinite(arr[key]).all(),key
    assert sum(v.nbytes for v in arr.values())==100*n==request['raw_stage_bytes']
    with np.load(a.root/profile['inputs']['terrain']['path'],allow_pickle=False) as original:
        for key in original.files:assert np.array_equal(arr['baseline_m' if key=='height_m' else key],original[key]),key
    with np.load(a.root/request['controls']['path'],allow_pickle=False) as source:control={key:source[key] for key in source.files}
    fixed=arr['authored_fixed']|arr['context_fixed'];ports=arr['outlets'];mask=arr['measurement_mask'];base=arr['baseline_m']
    assert int(fixed.sum())==interface['context_cells']+interface['authored_fixed_cells']==292993
    for key in ('height_m','initial_m','carved_m','requested_carved_m'):
        assert np.array_equal(arr[key][fixed],base[fixed]),key
    for key in ('initial_lower_m','initial_upper_m','feasibility_floor_m','cut_upper_m'):
        assert np.array_equal(arr[key][fixed],base[fixed]),key
    assert float(z[tuple(interface['anchor_yx'])])==interface['anchor_height_m']
    assert np.array_equal(z,arr['carved_m']) and not arr['conditioning_delta_m'].any()
    assert state['scientific_acceptance'] is False and state['novelty_qualified'] is False
    assert state['generation']['seed']==profile['seed']
    assert state['generation']['construction']=={key:value for key,value in profile['connectivity'].items() if key!='method'}
    selection_metadata={}
    for phase,key in (('initial','initial_witness'),('final','witness')):
        metadata=state['generation'][key];finite_metadata(metadata)
        assert metadata['selection']=='bounded_tree_l2'
        assert metadata['selection_objective']=='unweighted squared request error on the selected forest'
        assert metadata['exact_optimizer'] is False and metadata['selection_exact_float32_optimizer'] is False
        assert metadata['baseline_directions_required'] is False and metadata['metric_edge_units']=='metres'
        assert metadata['request_reference']=='float32 request with exact fixed controls'
        assert metadata['target_grade']==profile['connectivity']['minimum_grade']
        assert type(metadata['selection_continuous_blocks_pooled']) is int and 0<=metadata['selection_continuous_blocks_pooled']<n
        assert metadata['selection_max_rounding_adjustment_m']>=0
        assert metadata['selection_named_array_bytes_upper_bound']==72*n+256
        assert len(metadata['error_bracket_m'])==2 and 0<=metadata['error_bracket_m'][0]<=metadata['error_bracket_m'][1]
        assert type(metadata['error_search_iterations']) is int and 0<=metadata['error_search_iterations']<=32
        assert metadata['maximum_request_error_m']>=0
        selection_metadata[phase]=metadata
    report.update(method='bounded_l2_witness',selection_metadata=selection_metadata,
        exact_float32_optimizer_claimed=False,
        selection_verification_limit='Metadata custody, finite values and saved-field constraints are verified; continuous optimality and the reported rounding adjustment are not independently re-solved.')
    previous_dir=D.parent/'ft14';previous_report=previous_dir/'candidate_r1/out/REPORT.json'
    previous_state=read(previous_report);previous_entry=read(previous_dir/'candidate_r1/out/journal/commit-000001.json')
    previous_verify_path=previous_dir/'verify_r2/out/VERIFY.json';previous_verify=read(previous_verify_path)
    previous_morphology_path=previous_dir/'morphology_r1/out/MORPHOLOGY.json';previous_morphology=read(previous_morphology_path)
    assert previous_verify['passed'] is True and previous_morphology['passed'] is True
    assert sha(previous_report)==previous_verify['candidate_report_sha256']
    assert previous_entry['state']==previous_state
    assert previous_entry['blob']['sha256']==previous_verify['candidate_blob_sha256']==previous_morphology['source_blob_sha256']
    assert previous_morphology['phase_measurements']==previous_state['measurements']
    for key in ('metric_frame','seed','context_taper_m','inputs'):
        assert previous_state['profile'][key]==profile[key],key
    assert previous_state['generation']['construction']==state['generation']['construction']
    assert previous_state['generation']['targets']==state['generation']['targets']
    moments=previous_morphology['initial_change_moments']
    previous_initial=initial_summary(moments['initial_change_mean'],moments['initial_change_square'],
        moments['requested_mean'],moments['requested_square'],previous_morphology['cells_compared'])
    previous_initial.update(median_slope_deg=previous_morphology['phase_measurements']['initial']['slope_p50_deg'],
        slope_cells=previous_verify['phases']['initial']['slope_cells'])
    finite_metadata(previous_initial)
    report['initial_comparison']=dict(previous=previous_initial,previous_report_sha256=sha(previous_report),
        previous_verification_sha256=sha(previous_verify_path),previous_morphology_sha256=sha(previous_morphology_path),
        previous_blob_sha256=previous_entry['blob']['sha256'],
        moment_support='Every measurement-mask cell; equal-cell population moments of initial_m minus baseline_m, in float64.',
        slope_support='Every complete 3x3 measurement-mask stencil, using the unchanged physical descriptor arithmetic.',
        rms_interpretation='RMS includes mean displacement bias; demeaned variance is reported separately and is not proof of retained fine detail.',
        previous_evidence='Retained ft14 summaries joined to the successful independent verification; previous terrain is not reloaded.')
    prior_dir=a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/lp5012/candidate_r1/out'
    prior_state=read(prior_dir/'REPORT.json');prior_entry=read(prior_dir/'journal/commit-000001.json')
    prior_blob=prior_dir/'journal'/prior_entry['blob']['path']
    assert sha(prior_blob)==prior_entry['blob']['sha256']
    assert state['generation']['targets']==prior_state['generation']['targets']
    with np.load(prior_blob,allow_pickle=False) as previous:
        assert np.array_equal(arr['requested_initial_delta_m'],previous['requested_initial_delta_m'])
    report.update(cells=n,fixed_cells=int(fixed.sum()),anchor_height_m=float(z[tuple(interface['anchor_yx'])]),
        all_saved_fields_read=22,retained_raw_bytes=100*n,identical_requested_initialization=True,
        prior_blob_sha256=prior_entry['blob']['sha256'],maximum_raise_m=0.)
    progress('All 22 saved fields, original controls, anchor and requested initialization verified.')

    # The routing metric promotes its stored float32 row vectors before metres.
    north_km=float(np.float32(frame['dlat_deg']*M.KM_PER_DEG));dy=north_km*1000
    latitude=frame['lat_n']-(np.arange(h)+.5)*frame['dlat_deg']
    east_km=(frame['dlon_deg']*M.KM_PER_DEG*np.cos(np.radians(latitude))).astype(np.float32).astype(float)
    dx=east_km*1000
    grade=profile['connectivity']['minimum_grade'];witness_checks={}
    for name,field,origin,prefix in (('initial',arr['initial_m'],base,'initial_'),('final',z,arr['initial_m'],'')):
        rec=arr[prefix+'witness_receiver'].ravel();drop=arr[prefix+'witness_drop_m'].ravel();edges=uphill=adaptive=0;lowest=float('inf')
        for first in range(0,n,200000):
            end=min(n,first+200000);ids=np.arange(first,end);rr=rec[first:end];dd=drop[first:end];terminal=ports.ravel()[first:end]
            assert np.array_equal(rr<0,terminal) and np.all((rr>=-1)&(rr<n))
            assert np.all(dd[terminal]==0);edge=rr>=0;ii=ids[edge];jj=rr[edge];declared=dd[edge]
            sy,sx=np.divmod(ii,w);ty,tx=np.divmod(jj,w);dr=ty-sy;dc=tx-sx
            assert np.all(np.maximum(abs(dr),abs(dc))==1)
            length=np.hypot(dr*dy,dc*dx[sy]);fall=origin.ravel()[ii].astype(float)-origin.ravel()[jj]
            wanted=np.where(fall>0,np.minimum(grade*length,.5*fall),grade*length)
            np.testing.assert_allclose(declared,wanted,rtol=2e-14,atol=0.)
            assert np.all(declared>0) and np.all(field.ravel()[ii].astype(float)-field.ravel()[jj]>=declared)
            # DIAGNOSIS.json proves the strict report count differs at equality
            # solely from hypot's unit operation order. Keep the independent
            # metre geometry/drop checks above; reproduce the report's km-first
            # arithmetic for this descriptive count only, with no tolerance.
            report_length=np.hypot(dr*north_km,dc*east_km[sy])*1000
            edges+=len(ii);uphill+=int(np.count_nonzero(fall<=0));adaptive+=int(np.count_nonzero(declared<grade*report_length))
            if len(ii):lowest=min(lowest,float(np.min(declared/length)))
        # Strict descent forbids cycles, and only ports terminate this finite graph.
        assert edges==n-int(ports.sum())
        witness_checks[name]=dict(edges=edges,all_cells_reach_ports=True,uphill_in_origin=uphill,adaptive_edges=adaptive,minimum_grade=lowest,
            reachability_proof='Finite strict-descent graph with only declared ports as terminals.')
        published=state['generation']['initial_witness' if prefix else 'witness']
        assert adaptive==published['adaptive_edges']
        np.testing.assert_allclose(lowest,published['minimum_witness_grade'],rtol=2e-14,atol=0.)
    report['witness_checks']=witness_checks
    progress('Both complete witness forests independently satisfy physical drops and port reachability.')

    halo=np.empty((h+4,w+4),np.float32);halo[2:-2,2:-2]=z
    fy,fx=control['halo_yx'].T;halo[fy+2,fx+2]=control['halo_height_m']
    dirs=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
    def choose(yy,xx):
        yy,xx=np.broadcast_arrays(yy,xx);here=halo[yy+2,xx+2].astype(float)
        best=np.full(yy.shape,-1.);ry=np.full(yy.shape,-999,np.int32);rx=ry.copy()
        lat=frame['lat_n']-(yy+.5)*frame['dlat_deg'];east=(frame['dlon_deg']*M.KM_PER_DEG*np.cos(np.radians(lat))).astype(np.float32).astype(float)
        for sy,sx in dirs:
            yt,xt=yy+sy,xx+sx;neighbor=halo[yt+2,xt+2];length=np.hypot(sy*north_km,sx*east)*1000
            slope=(here-neighbor)/length;take=(neighbor<here)&(slope>best)
            best[take]=slope[take];ry[take]=yt[take];rx[take]=xt[take]
        return ry,rx
    actual=arr['receiver'];exits=[]
    for first in range(0,h,64):
        yy=np.arange(first,min(first+64,h))[:,None];xx=np.arange(w)[None,:];ry,rx=choose(yy,xx)
        outside=(ry>=-1)&((ry==-1)|(ry==h)|(rx==-1)|(rx==w));iy,ix=np.nonzero(outside)
        exits.extend(zip((iy+first).tolist(),ix.tolist(),ry[outside].tolist(),rx[outside].tolist()))
        expected_receiver=np.where((ry>=0)&(ry<h)&(rx>=0)&(rx<w),ry*w+rx,-1)
        assert np.array_equal(expected_receiver,actual[first:first+len(yy)])
    assert sorted(exits)==sorted(map(tuple,control['outgoing_yxyx']))
    first=(fy>=-1)&(fy<=h)&(fx>=-1)&(fx<=w);gy,gx=fy[first],fx[first];ry,rx=choose(gy,gx)
    inward=(ry>=0)&(ry<h)&(rx>=0)&(rx<w)
    assert sorted(zip(gy[inward],gx[inward],ry[inward],rx[inward]))==sorted(map(tuple,control['incoming_yxyx']))
    outgoing=control['outgoing_yxyx'];oy,ox,ty,tx=outgoing.T
    assert np.array_equal(z[oy,ox].astype(float)-halo[ty+2,tx+2],control['outgoing_drop_m'])
    lengths=np.hypot((ty-oy)*north_km,(tx-ox)*dx[oy]/1000)*1000
    np.testing.assert_allclose(lengths,control['outgoing_length_m'],rtol=2e-7,atol=1e-6)
    r=actual.ravel();linked=r>=0;assert np.all(z.ravel()[linked]>z.ravel()[r[linked]])
    roots=np.arange(n,dtype=np.int32);roots[linked]=r[linked]
    for _ in range(n.bit_length()+1):
        nxt=roots[roots]
        if np.array_equal(nxt,roots):break
        roots=nxt
    else:raise AssertionError('Cycle in saved raw receivers')
    reached=ports.ravel()[roots];pits=(r<0)&~ports.ravel()
    report.update(candidate_drainage_pass=bool(reached.all()),unconnected_cells=int((~reached).sum()),raw_interior_pits=int(pits.sum()),
        every_raw_receiver_recomputed=True,all_boundary_interfaces_exact=True,incoming_edges=len(control['incoming_yxyx']),outgoing_edges=len(outgoing))
    assert reached.all() and not pits.any()
    assert state['generation']['raw_interior_terminals']==0 and state['generation']['component_drainage_pass'] is True
    del roots,nxt,reached,halo
    progress('All raw receivers, incoming/outgoing crossings and complete raw drainage verified.')

    # Reuse the proven finite-radius tree query. No distant nearest search is
    # needed beyond the taper, where the taper is exactly one by definition.
    yy,xx=np.nonzero(fixed);la=frame['lat_n']-(yy+.5)*frame['dlat_deg'];lo=frame['lon_w']+(xx+.5)*frame['dlon_deg']
    tree=cKDTree(M.unit_xyz(la,lo));taper_length=profile['context_taper_m']
    search_bound=2*np.sin((taper_length+1)/(2000*M.RADIUS_KM));epsilon=1e-7
    initial=arr['initial_m'];desired=arr['requested_initial_delta_m'];requested=arr['requested_carved_m']
    maximum_displacement=maximum_cut=maximum_relaxation=0.;requested_volume=realized_volume=desired_sq=actual_sq=0.;relaxed=canceled=requested_count=0
    moment_cells=0;moment_sum=moment_square=requested_sum=requested_square=0.
    maximum_initial_request_error=maximum_final_request_error=0.
    assert not mask[[0,-1],:].any() and not mask[:,[0,-1]].any()
    area_row=frame['dlat_deg']*frame['dlon_deg']*M.KM_PER_DEG**2*np.cos(np.radians(latitude))
    for first in range(0,n,65536):
        end=min(n,first+65536);ids=np.arange(first,end);yy,xx=np.divmod(ids,w)
        la=frame['lat_n']-(yy+.5)*frame['dlat_deg'];lo=frame['lon_w']+(xx+.5)*frame['dlon_deg']
        chord,_=tree.query(M.unit_xyz(la,lo),workers=1,distance_upper_bound=search_bound)
        distance=2000*M.RADIUS_KM*np.arcsin(np.clip(chord/2,0,1))
        assert np.array_equal(mask.ravel()[ids],distance>=taper_length)
        fraction=np.clip(distance/taper_length,0,1);taper=fraction*fraction*(3-2*fraction)
        initial_budget=profile['connectivity']['max_initial_adjustment_m']*taper
        cut_budget=min(.55*state['generation']['targets']['relief_1km_mw_m'],profile['connectivity']['max_cut_m'])*taper
        bb=base.ravel()[ids].astype(float);ii=initial.ravel()[ids].astype(float);ff=z.ravel()[ids].astype(float);wish=requested.ravel()[ids].astype(float)
        assert np.all(abs(ii-bb)<=initial_budget+epsilon)
        assert np.all(ff<=ii) and np.all(ii-ff<=cut_budget+epsilon)
        il=arr['initial_lower_m'].ravel()[ids].astype(float);iu=arr['initial_upper_m'].ravel()[ids].astype(float)
        fl=arr['feasibility_floor_m'].ravel()[ids].astype(float);fu=arr['cut_upper_m'].ravel()[ids].astype(float)
        assert np.all(il<=ii) and np.all(ii<=iu) and np.all(il>=bb-initial_budget-epsilon) and np.all(iu<=bb+initial_budget+epsilon)
        assert np.all(fl<=ff) and np.all(ff<=fu) and np.all(fl>=ii-cut_budget-epsilon) and np.all(fu<=ii)
        np.testing.assert_array_equal(ii-bb-desired.ravel()[ids],arr['initial_bound_adjustment_m'].ravel()[ids])
        np.testing.assert_array_equal(ff-wish,arr['cut_bound_adjustment_m'].ravel()[ids])
        assert np.all(wish<=ii)
        realized=ii-ff;wanted=ii-wish;relax=ff-wish;free=~fixed.ravel()[ids]
        maximum_displacement=max(maximum_displacement,float(np.max(abs(ii-bb))))
        maximum_cut=max(maximum_cut,float(realized.max()));maximum_relaxation=max(maximum_relaxation,float(relax.max()))
        requested_volume+=float(np.sum(wanted*area_row[yy]))*1e6;realized_volume+=float(np.sum(realized*area_row[yy]))*1e6
        desired_sq+=float(np.sum(desired.ravel()[ids][free]**2));actual_sq+=float(np.sum((ii-bb)[free]**2))
        measured=mask.ravel()[ids];change=(ii-bb)[measured];wanted_delta=desired.ravel()[ids][measured]
        moment_cells+=int(measured.sum());moment_sum+=float(change.sum());moment_square+=float(np.sum(change**2))
        requested_sum+=float(wanted_delta.sum());requested_square+=float(np.sum(wanted_delta**2))
        float32_request=(bb+desired.ravel()[ids]).astype(np.float32).astype(float)
        float32_request[~free]=bb[~free]
        maximum_initial_request_error=max(maximum_initial_request_error,float(np.max(abs(ii-float32_request))))
        maximum_final_request_error=max(maximum_final_request_error,float(np.max(abs(ff-wish))))
        relaxed+=int(np.count_nonzero(relax>0));canceled+=int(np.count_nonzero((wanted>0)&(realized==0)));requested_count+=int(np.count_nonzero(wanted>0))
    del tree
    assert moment_cells==int(mask.sum())==previous_initial['measurement_cells']
    current_initial=initial_summary(moment_sum/moment_cells,moment_square/moment_cells,
        requested_sum/moment_cells,requested_square/moment_cells,moment_cells)
    report['initial_comparison']['current']=current_initial
    for key in ('requested_mean_m','requested_mean_square_m2','requested_variance_m2','requested_rms_m'):
        np.testing.assert_allclose(current_initial[key],previous_initial[key],rtol=1e-12,atol=1e-12)
    assert maximum_initial_request_error==selection_metadata['initial']['maximum_request_error_m']
    assert maximum_final_request_error==selection_metadata['final']['maximum_request_error_m']
    report.update(maximum_initial_displacement_m=maximum_displacement,maximum_total_cut_m=maximum_cut,maximum_relaxed_cut_m=maximum_relaxation,
        requested_cut_volume_m3=requested_volume,realized_cut_volume_m3=realized_volume,
        realized_fraction_of_requested_cut_volume=realized_volume/requested_volume if requested_volume else None,
        retained_perturbation_rms_ratio=math.sqrt(actual_sq/desired_sq) if desired_sq else None,
        cut_relaxed_cells=relaxed,completely_cancelled_cut_cells=canceled,requested_cut_cells=requested_count,
        measurement_mask_independently_checked=True,all_intervals_independently_bounded=True,initial_adjustment_reconstructed=True)
    np.testing.assert_allclose(report['retained_perturbation_rms_ratio'],state['generation']['retained_perturbation_rms_ratio'],rtol=1e-12,atol=1e-12)
    assert state['generation']['maximum_conditioning_raise_m']==0 and state['generation']['conditioning_volume_m3']==0
    progress('Every measurement-mask cell, physical local budget and retained adjustment verified.')

    # Independent referee arithmetic from the prior full-frame verifier.
    # This does not re-run generated_metric_summary or change its definition.
    phi=np.radians(latitude)[:,None];phi0=np.radians(frame['lat_n']-h*frame['dlat_deg']/2)
    lon=frame['lon_w']+(np.arange(w)+.5)*frame['dlon_deg'];dl=np.radians(lon-(frame['lon_w']+w*frame['dlon_deg']/2))[None,:]
    radius=M.KM_PER_DEG*180/np.pi*1000;east=radius*np.cos(phi)*np.sin(dl)
    north=radius*(np.cos(phi0)*np.sin(phi)-np.sin(phi0)*np.cos(phi)*np.cos(dl))
    measure_dx=((dx/1000).astype(np.float32)*np.float32(1000)).astype(float)
    inner=sliding_window_view(mask,(3,3)).all(axis=(-1,-2));design=np.column_stack((np.ones(int(mask.sum())),east[mask],north[mask]))
    phase_checks={}
    for phase,key in (('initial','initial_m'),('final','height_m')):
        field=arr[key].astype(float);published=state['measurements'][phase];support=state['physical_measurement_support'][phase]
        assert support['metrics']==published and support['metric_frame']==frame and support['complete_contributor_support'] is True
        gy=(field[2:,1:-1]-field[:-2,1:-1])/(2*dy);gx=(field[1:-1,2:]-field[1:-1,:-2])/(2*measure_dx[1:-1,None])
        slopes=np.degrees(np.arctan(np.hypot(gy,gx)))[inner]
        assert len(slopes)==support['slope_cells']
        slope_percentiles=np.percentile(slopes,[50,90])
        np.testing.assert_allclose(slope_percentiles,[published['slope_p50_deg'],published['slope_p90_deg']],rtol=1e-10,atol=1e-9)
        if phase=='initial':
            current_initial.update(median_slope_deg=float(slope_percentiles[0]),slope_cells=len(slopes))
            assert current_initial['slope_cells']==previous_initial['slope_cells']
        relief=physical_relief(field,mask,dy,measure_dx);assert len(relief)==published['relief_1km_mw_m_centres']
        np.testing.assert_allclose(np.median(relief),published['relief_1km_mw_m'],rtol=1e-10,atol=1e-7)
        coef=np.linalg.lstsq(design,field[mask],rcond=None)[0];detrend=field-(coef[0]+coef[1]*east+coef[2]*north);rms=[];pair_total=0
        for lag in (100.,200.,400.,800.,1600.):
            total=0.;count=0
            for y in range(h):
                length=lag/measure_dx[y];low=int(math.floor(length));high=int(math.ceil(length));fraction=length-low;limit=w-high
                eligible=sliding_window_view(mask[y],high+1).all(axis=-1)
                inc=(1-fraction)*detrend[y,low:low+limit]+fraction*detrend[y,high:]-detrend[y,:limit]
                total+=float(np.sum(inc[eligible]**2));count+=int(eligible.sum())
            length=lag/dy;low=int(math.floor(length));high=int(math.ceil(length));fraction=length-low;limit=h-high
            eligible=sliding_window_view(mask,high+1,axis=0).all(axis=-1)
            inc=(1-fraction)*detrend[low:low+limit]+fraction*detrend[high:]-detrend[:limit]
            total+=float(np.sum(inc[eligible]**2));count+=int(eligible.sum());published_lag=published['structure_increments'][str(lag)]
            assert count==published_lag['pairs'];np.testing.assert_allclose(total/count,published_lag['mean_square_m2'],rtol=1e-9,atol=1e-8)
            rms.append(np.sqrt(total/count));pair_total+=count
        hurst=float(np.polyfit(np.log([100,200,400,800,1600]),np.log(rms),1)[0])
        np.testing.assert_allclose(hurst,published['structure_hurst'],atol=1e-9)
        phase_checks[phase]=dict(slope_cells=len(slopes),complete_windows=len(relief),complete_segment_pairs=pair_total)
        progress('Independent complete-stencil descriptors verified: '+phase)
    assert state['measurements']['carved']==state['measurements']['final']
    assert state['physical_measurement_support']['carved']==state['physical_measurement_support']['final']
    phase_checks['carved']=dict(phase_checks['final'],reused_identical_saved_field_and_report=True)
    del design,field,detrend,east,north,gy,gx,inc,slopes,relief,eligible,inner
    report['phases']=phase_checks

    order,acyclic=route.kahn_order(r,np.ones(n,bool));assert acyclic
    area=np.broadcast_to(area_row[:,None],z.shape).copy();acc=np.zeros(n,float)
    E.accumulate_area(order[::-1],r,area.ravel(),acc);channels=acc.reshape(z.shape)>=.1
    np.savez_compressed(a.out/'DRAINAGE.npz',channels=channels,major_channels=acc.reshape(z.shape)>=1.,pits=pits.reshape(z.shape))
    cy,cx=np.nonzero(channels&(actual>=0));targets=actual[cy,cx];ty,tx=np.divmod(targets,w)
    bins={str(direction):int(np.sum((ty-cy==direction[0])&(tx-cx==direction[1]))) for direction in dirs}
    assert set(state['reference_comparisons'])==set(previous_state['reference_comparisons'])
    for key,comparison in state['reference_comparisons'].items():
        assert comparison['bounds']==previous_state['reference_comparisons'][key]['bounds']
        assert comparison['value']==state['measurements']['final'][key]
        assert comparison['inside']==(comparison['bounds'][0]<=comparison['value']<=comparison['bounds'][1])
    assert state['all_reference_ranges_met']==all(v['inside'] for v in state['reference_comparisons'].values())
    report.update(passed=True,verification_passed=True,all_saved_stages_fixed_exact=True,channel_cells=int(channels.sum()),channel_direction_counts=bins,
        channel_east_west_fraction=float(np.mean(ty==cy)) if len(cy) else None,
        drainage_sha256=sha(a.out/'DRAINAGE.npz'),reference_ranges=state['reference_comparisons'],
        all_reference_ranges_met=state['all_reference_ranges_met'],completed_checks=completed,worker_seconds=time.perf_counter()-started,
        descriptor_readback='Independent complete-stencil arithmetic from the successful prior full-frame verifier; same documented referee definitions, not a new calibration framework.',
        limitations=['Source-bank, whole-district morphology and novelty acceptance remain open.',
            'The two-cell halo proves local receiving continuity only, not complete Palan Sea connection.',
            'Requested fields are checked for identity and adjustment reconstruction; the terrain constructor is never rerun.',
            'Selection metadata does not certify a globally optimal terrain, an exact float32 optimum, or morphology; RMS containing mean bias is not fine-detail retention.',
            'Channel masks reuse existing graph order/accumulation after independent routing and strict reachability checks; 0.1/1 km2 thresholds are display diagnostics.',
            'No final sea polygon, marine terrain, climate or full LP production certification.'])
    save('VERIFY.json',report)
except BaseException:
    failure=traceback.format_exc();(a.out/'FAILURE.txt').write_text(failure,encoding='utf-8')
    report.update(passed=False,completed_checks=completed,failure=failure)
    save('VERIFY.json',report)
    raise
