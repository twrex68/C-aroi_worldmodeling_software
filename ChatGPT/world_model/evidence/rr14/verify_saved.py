"""Saved-component checks with independent routing, distances and bounds.

REUSE CHECK: extend the retained directional diagnostic's direct D8 oracle
and existing descriptor consumer. Numerical code and saved fields are not
modified. Geometry/nearest-control distances and path accounting below do
not call the producer's router, interval kernels or spatial tree.
"""
import argparse,hashlib,json,math,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
import numpy as np
from world_model.district_descriptors_v4 import generated_metric_summary
D=Path(__file__).parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def load(folder):
    state=read(folder/'REPORT.json');entry=read(folder/'journal/commit-000001.json');blob=folder/'journal'/entry['blob']['path']
    assert sha(blob)==entry['blob']['sha256']
    with np.load(blob,allow_pickle=False) as f:arrays={k:f[k] for k in f.files}
    return state,arrays,entry['blob']['sha256']
try:
    report,v,blobhash=load(D/'candidate_r1/out')
    old,ov,oldhash=load(a.root/'ChatGPT/world_model/evidence/br14/candidate_r1/out')
    profile=report['profile'];f=profile['metric_frame'];H,W=v['height_m'].shape;n=H*W
    fixed=v['authored_fixed']|v['context_fixed'];ports=v['outlets'];base=v['baseline_m']
    for key in ('baseline_m','authored_fixed','context_fixed','outlets'):np.testing.assert_array_equal(v[key],ov[key])
    yy,xx=np.indices((H,W));radius=10512.07*1000.;kmdeg=2*math.pi*(radius/1000)/360
    lat=np.radians(f['lat_n']-(yy+.5)*f['dlat_deg']);lon=np.radians(f['lon_w']+(xx+.5)*f['dlon_deg'])
    # Reproduce only the documented float32 metric storage, from independent
    # spherical expressions; no geometry adapter is used.
    dx=(kmdeg*f['dlon_deg']*np.cos(lat)).astype(np.float32).astype(float)*1000
    dy=float(np.float32(kmdeg*f['dlat_deg']))*1000
    area=dx*dy/1e6
    def routing(z,old_square=False):
        best=np.zeros(z.shape);rec=np.full(z.shape,-1,np.int64)
        for dr in (-1,0,1):
            for dc in (-1,0,1):
                if dr==dc==0:continue
                sy=slice(max(0,-dr),min(H,H-dr));sx=slice(max(0,-dc),min(W,W-dc))
                ty=slice(max(0,dr),min(H,H+dr));tx=slice(max(0,dc),min(W,W+dc))
                length=50*np.hypot(dr,dc) if old_square else np.hypot(dr*dy,dc*dx[sy,sx])
                slope=(z[sy,sx].astype(float)-z[ty,tx])/length;take=slope>best[sy,sx]
                rec[sy,sx]=np.where(take,yy[ty,tx]*W+xx[ty,tx],rec[sy,sx]);best[sy,sx]=np.maximum(best[sy,sx],slope)
        rec[ports]=-1
        return rec.ravel()
    baseline_rec=routing(base)
    assert profile['metric_frame']==old['profile']['metric_frame']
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
    stages={};receivers={};accumulations={}
    common=v['measurement_mask']&ov['measurement_mask']
    for name,z in [('baseline',base),('initial',v['initial_m']),('requested_carved',v['requested_carved_m']),('final',v['height_m']),('prior_final',ov['height_m'])]:
        rec=routing(z);receivers[name]=rec
        np.testing.assert_array_equal(z[fixed],base[fixed])
        reached=ports.ravel().copy();acc=area.ravel().copy();run=np.zeros(n)
        linked=rec>=0;dr=np.zeros(n,int);dc=np.zeros(n,int)
        dr[linked]=rec[linked]//W-yy.ravel()[linked];dc[linked]=rec[linked]%W-xx.ravel()[linked]
        for node in np.argsort(z.ravel()):
            parent=rec[node]
            if parent>=0:
                reached[node]=reached[parent]
                L=math.hypot(dr[node]*dy,dc[node]*dx.ravel()[node])
                run[node]=L+(run[parent] if dr[node]==dr[parent] and dc[node]==dc[parent] else 0.)
        for node in np.argsort(-z.ravel()):
            if rec[node]>=0:acc[rec[node]]+=acc[node]
        if name in ('baseline','initial','final','prior_final'):assert reached.all(),name
        channel=common.ravel()&linked&(acc>=.1)
        stages[name]=dict(reached_cells=int(reached.sum()),interior_sinks=int(np.sum((rec<0)&~ports.ravel())),
            common_interior_channel_cells=int(channel.sum()),
            channel_east_west_fraction=float(np.mean(dr[channel]==0)),
            channel_cardinal_fraction=float(np.mean((dr[channel]==0)|(dc[channel]==0))),
            channel_baseline_direction_fraction=float(np.mean(rec[channel]==baseline_rec[channel])),
            channel_straight_remaining_m_p50_p90_max=[float(q) for q in np.quantile(run[channel],[.5,.9,1])])
        accumulations[name]=acc.reshape((H,W))
    np.testing.assert_array_equal(receivers['final'],v['receiver'].ravel())
    for source,target in profile['required_connections']:
        cursor=source;seen=set()
        while cursor>=0 and cursor!=target and cursor not in seen:
            seen.add(cursor);cursor=int(receivers['final'][cursor])
        assert cursor==target

    # Independent all-cell nearest fixed-centre distance via haversine chunks.
    fla, flo=lat[fixed],lon[fixed];dist=np.empty(n)
    for first in range(0,n,1024):
        la=lat.ravel()[first:first+1024,None];lo=lon.ravel()[first:first+1024,None]
        hav=np.sin((la-fla)/2)**2+np.cos(la)*np.cos(fla)*np.sin((lo-flo)/2)**2
        dist[first:first+len(la)]=2*radius*np.arcsin(np.sqrt(hav.min(axis=1)))
    distance=dist.reshape((H,W));t=np.clip(distance/profile['context_taper_m'],0,1);taper=t*t*(3-2*t)
    epsilon=1e-7 # metres; spherical nearest-point arithmetic only
    initial=v['initial_m'];final=v['height_m'];desired=v['requested_initial_delta_m'];requested=v['requested_carved_m']
    budget=profile['connectivity']['max_initial_adjustment_m']*taper
    cap=np.minimum(.55*report['generation']['targets']['relief_1km_mw_m'],profile['connectivity']['max_cut_m'])*taper
    assert np.all(abs(initial.astype(float)-base)<=budget+epsilon)
    assert np.all(final<=initial) and np.all(initial.astype(float)-final<=cap+epsilon)
    assert np.all(v['initial_lower_m']<=initial) and np.all(initial<=v['initial_upper_m'])
    assert np.all(v['feasibility_floor_m']<=final) and np.all(final<=v['cut_upper_m'])
    np.testing.assert_array_equal(final,v['carved_m']);assert np.all(v['conditioning_delta_m']==0)
    np.testing.assert_array_equal(initial.astype(float)-base-desired,v['initial_bound_adjustment_m'])
    np.testing.assert_array_equal(final.astype(float)-requested,v['cut_bound_adjustment_m'])
    for name,z in [('initial',initial),('carved',final),('final',final)]:
        assert generated_metric_summary(z,v['measurement_mask'],f)==report['physical_measurement_support'][name]
    # The consumer requires the complete 3x3 contributor stencil, including
    # diagonal mask cells; v1 incorrectly used only the four gradient neighbors.
    mask=np.array(v['measurement_mask'],bool);inside=np.zeros_like(mask)
    inside[1:-1,1:-1]=True
    for dr in (-1,0,1):
        for dc in (-1,0,1):inside[1:-1,1:-1]&=mask[1+dr:H-1+dr,1+dc:W-1+dc]
    gy,gx=np.gradient(np.where(mask,final,np.nan).astype(float));slopes=np.degrees(np.arctan(np.hypot(gy/dy,gx/dx)))[inside]
    np.testing.assert_allclose(np.quantile(slopes,[.5,.9]),[report['measurements']['final']['slope_p50_deg'],report['measurements']['final']['slope_p90_deg']],rtol=2e-7)
    requested_cut=initial.astype(float)-requested;realized_cut=initial.astype(float)-final;relax=final.astype(float)-requested
    fractional=float(np.sum(realized_cut*area)/np.sum(requested_cut*area))
    result=dict(passed=True,candidate_blob_sha256=blobhash,prior_blob_sha256=oldhash,cells=n,fixed_cells=int(fixed.sum()),
        witness_checks=witness_checks,identical_requested_initialization=True,stage_routing=stages,common_measurement_cells=int(common.sum()),
        maximum_initial_displacement_m=float(np.max(abs(initial.astype(float)-base))),
        maximum_total_cut_m=float(realized_cut.max()),maximum_relaxed_cut_m=float(relax.max()),
        cut_relaxed_cells=int(np.count_nonzero(relax>0)),requested_cut_cells=int(np.count_nonzero(requested_cut>0)),
        completely_cancelled_cut_cells=int(np.count_nonzero((requested_cut>0)&(realized_cut==0))),
        realized_fraction_of_requested_cut_volume=fractional,
        retained_perturbation_rms_ratio=float(np.linalg.norm((initial.astype(float)-base)[~fixed])/np.linalg.norm(desired[~fixed])),
        source_comparisons=report['reference_comparisons'],
        descriptor_readback='Existing consumer repeated exactly; slope quantiles also checked independently. Relief/Hurst not a new independent measurement implementation.',
        limitations=['Raw routing of requested dissection may stop at pits; it is not complete hydrology.',
            'Directional metrics reuse the prior review 0.1 km2 display threshold; no realism cutoff is asserted.',
            'Prior v142 and new v143 use identical requested initialization; later requested cuts can differ because initialization changes.',
            'No Earth morphology/novelty acceptance or full-size execution release.'],scientific_acceptance=False)
    np.savez_compressed(a.out/'ROUTING.npz',**{name+'_area_km2':v for name,v in accumulations.items()},common_measurement_mask=common)
    (a.out/'VERIFY.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
except Exception:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
