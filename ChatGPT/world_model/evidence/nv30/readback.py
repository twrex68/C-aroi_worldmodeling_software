"""Read all installed navigation controls, recalculate capacities, and test a historical Saral flow case."""
import math
import os
from pathlib import Path

import numpy as np

from world_model.lp_north_confluence import TangentPlane
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from extension import HERE, POLICY, dispatch, input_strip, publish_files, save
from turns import lake_source


def integration(heights):
    """Closed-form integrals for linearly interpolated submerged section segments."""
    mid=heights.shape[1]//2
    good=np.isfinite(heights)&(heights>0)
    left = np.cumsum(~good[:,mid::-1],axis=1)[:,::-1]==0
    right = np.cumsum(~good[:,mid:],axis=1)==0
    connected=np.hstack((left[:,:-1],right))
    use=connected[:,:-1]&connected[:,1:]
    low=np.where(use,np.minimum(heights[:,:-1],heights[:,1:]),0.)
    high=np.where(use,np.maximum(heights[:,:-1],heights[:,1:]),0.)
    area=(25.*(low+high)).sum(axis=1)
    u=np.divide(low-high,high,out=np.zeros_like(high),where=high>0)
    fac=np.ones_like(high)
    nz=(u!=0)&(u>-1.)
    fac[nz]=np.expm1((8./3.)*np.log1p(u[nz]))/((8./3.)*u[nz])
    fac[u==-1.]=3./8.
    k=(50.*fac*high**(5./3.)).sum(axis=1)
    speed=heights[:,mid-1:mid+2].max(axis=1)**(2./3.)/k
    return area,k,speed


def historical(data, doc, store):
    """The previous basin solution supplies a stress hydrograph only."""
    folder=data/'v3_new_world/modeling/intermediates/rf1/l8_routing_20260924_v16_p2d_lp'
    prov=load_json(folder/'PROVENANCE.json')
    hist=folder/'lp_l8.npz'
    for item in prov['outputs']:
        if Path(item['path']).name in ('lp_l8.npz','lp_l8_report.json'):
            assert file_identity(data/item['path'])=={'bytes':item['bytes'],'sha256':item['sha256']}
    report=load_json(folder/'lp_l8_report.json')
    saral=next(r for r in report['ruled_lakes'] if r['lakes']==[3])
    old=np.asarray(saral['exit_yx'])
    lake_origin,dep,_,_=lake_source(data,'saral')
    # Check that this particular historical reservoir covers Saral's signed
    # lake. Reservoir ordinal 3 in the old file differs from today's lake code.
    with np.load(hist) as h:
        labels=h['reservoir']
        legacy_id=labels[tuple(old)]
        assert legacy_id>0
        ys,xs=np.nonzero(np.isfinite(dep)); ys+=lake_origin[0];xs+=lake_origin[1]
        coverage=float(np.mean(labels[ys,xs]==legacy_id))
        assert coverage>.8
        flat=np.ravel_multi_index(tuple(old),labels.shape)
        ids=h['river_idx']
        pos=np.searchsorted(ids,flat)
        assert ids[pos]==flat
        q=h['river_Q_phase_m3s'][pos].astype(float)
        annual=float(h['Q_ann_m3s'][tuple(old)])
    assert q.shape==(16,) and (q>=0).all() and abs(q.mean()-annual)<.01
    rec=doc['controls']['south']
    with np.load(store/rec['file']) as z:
        at_mouth=(z['chainage_m']<=5000)
        factor=float(z['lane_m_s_per_m3_s'][at_mouth].max())
        conditional=doc['through_water_trial_km_h']-3.6*factor*q
    return dict(source_basin='Historical reservoir numbered 3, at Saral',native_outlet_yx=old.tolist(),
                source_report=file_identity(folder/'lp_l8_report.json'),source_archive=file_identity(hist),
                current_saral_bed_share_inside_historical_reservoir=coverage,archive_phase_mean_m3s=annual,
                old_report_water_budget_outflow_m3s=saral['outflow_m3s'],old_discharge_m3s=q.tolist(),
                conditional_upstream_km_h=conditional.tolist(),
                trial_phases_above_upstream_target=int((conditional>=doc['upstream_target_trial_km_h']).sum()),
                trial_phases_positive=int((conditional>0).sum()),lowest_trial_upstream_km_h=float(conditional.min()),
                location='First 5 km below Saral, before any added tributary discharge. Near-head bottleneck. Historical outlet flows applied at the current lake stage.',
                scope='This old routed reservoir predates the current terrain, lake elevations, connected drainage and tuned climate rerun. It supplies sensitivity values for the present section geometry. Three reservoirs globally reached the old spinup limit; their identities were not retained in the public report.')


def verify_turns(store,data,meta):
    verified={}
    for name,entry in meta['ports'].items():
        grid=load_json(store/f"restart/inland/{entry['reach']}/grid.json")
        plane=TangentPlane(grid['affine_native_centers_to_lonlat'],grid['planet_radius_m'],entry['terminal_native_yx'])
        origin,base,stage,_=lake_source(data,name)
        with np.load(store/entry['file']) as z:
            rail,_=plane.project(z['native_y'],z['native_x'])
            np.testing.assert_allclose(rail[0],rail[-1,::-1],rtol=0,atol=1e-5)
            np.testing.assert_allclose(rail[0,2],0.,rtol=0,atol=1e-5)
            rails=rail[:,4]-rail[:,0]
            np.testing.assert_allclose(np.linalg.norm(rails,axis=1),100.,rtol=0,atol=1e-5)
            tangents=rails[:,[1,0]]*np.array([1.,-1.])/100.
            angles=np.unwrap(np.arctan2(tangents[:,1],tangents[:,0]))
            chain=z['station_m']
            assert (np.diff(chain)>0).all() and np.diff(chain).max()<25.000001
            np.testing.assert_allclose(abs(np.diff(angles))*150.,np.diff(chain),atol=1e-5,rtol=0)
            np.testing.assert_allclose(abs(angles[-1]-angles[0]),math.pi,atol=1e-6)
            forward_mid=tangents[:-1]+tangents[1:]
            forward_mid/=np.linalg.norm(forward_mid,axis=1,keepdims=True)
            step=np.diff(rail[:,2],axis=0)
            np.testing.assert_allclose(step/np.linalg.norm(step,axis=1,keepdims=True),forward_mid,atol=1e-6,rtol=0)
            angles=np.linspace(0,2*np.pi,361)
            truth=set(map(tuple,z['source_cells_yx']))
            # Probe every 1 degree around all retained enclosing circles and their centres.
            cap=62.5
            p=rail[:,2,None,:]+cap*np.stack([np.cos(angles),np.sin(angles)],axis=1)
            py,px=plane.native(p[...,0],p[...,1])
            keys=set(map(tuple,np.floor(np.stack([py,px],axis=-1)+.5).astype(int).reshape(-1,2)))
            assert keys<=truth
            cells=np.asarray(sorted(truth))-origin
            d=base[cells[:,0],cells[:,1]]
            assert np.isfinite(d).all() and d.min()==entry['minimum_depth_m']
            yi,xi=np.floor(z['native_y']+.5).astype(int)-origin[0],np.floor(z['native_x']+.5).astype(int)-origin[1]
            np.testing.assert_array_equal(z['bed_m'],stage-base[yi,xi])
            np.testing.assert_array_equal(z['stage_m'],np.full_like(z['bed_m'],stage))
            verified[name]=dict(minimum_turn_depth_m=float(d.min()),native_cells=len(cells),tracks=len(rail)*rail.shape[1],
                                arc_length_m=float(chain[-1]),swept_cap_probes=int(p.shape[0]*p.shape[1]))
    return verified


def main(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(POLICY)
    from limits import hydraulics
    # A flat, uniformly deep section distributes flow exactly at Q/A. An
    # isolated deep pool beyond a dry separator contributes no through-flow.
    for span in (350, 850):
        x=np.arange(-span,span+50,50.)
        hi=np.full((2,len(x)),8.)
        hi[1,-2]=np.nan
        hi[1,-1]=900.
        area,k,speed=hydraulics(hi,x)[:3]
        expect=np.array([2*span,2*span-100])*8.
        np.testing.assert_allclose(area,expect,rtol=1e-14)
        np.testing.assert_allclose(speed,1./expect,rtol=1e-14)
        np.testing.assert_allclose(k,expect*8.**(2./3.),rtol=1e-14)
    store=Path(policy['destination'])
    idx='restart/inland/cargo-operating-controls-v1.json'
    turnidx='restart/inland/cargo-turnarounds-v1.json'
    doc=load_json(store/idx)
    for name in ('cargo-operating-controls-v1','cargo-turnarounds-v1'):
        batch=load_json(store/f'releases/{name}.json')
        for path,identity in batch['files'].items():
            assert file_identity(store/path)==identity
    base=load_json(store/'restart/inland/index.json')
    flanks=load_json(store/'restart/inland/northern-flanks-v1.json')
    exts={(r['reach'],r['first']):r for r in flanks['chunks']}
    maxima={}
    worst=0.
    count=0
    for key,reach in base['reaches'].items():
        info=doc['controls'][key]
        with np.load(store/info['file']) as nav:
            for chunk in reach['chunks']:
                a,b=chunk['stations']
                with input_strip(store,chunk) as src:
                    h=src['stage_m']-src['bed_m']
                    np.testing.assert_array_equal(nav['native_y'][a:b],src['native_y'][:,h.shape[1]//2])
                    np.testing.assert_array_equal(nav['chainage_m'][a:b],src['chainage_m'])
                ext=exts.get((key,a))
                if ext:
                    with np.load(store/ext['file']) as t:
                        extra=t['stage_m']-t['bed_m']
                        h=np.column_stack((extra[:,:60],h,extra[:,62:]))
                area,k,speed=integration(h)
                np.testing.assert_allclose(nav['section_area_m2'][a:b],area,atol=1e-7,rtol=1e-12)
                diff=float(np.max(abs(k-nav['integral_h5_3'][a:b])/k))
                worst=max(worst,diff)
                assert diff<1e-6
                np.testing.assert_allclose(nav['lane_m_s_per_m3_s'][a:b],speed,rtol=1e-6,atol=0.)
                count+=b-a
            maxima[key]=float(nav['lane_m_s_per_m3_s'].max())
    assert count==doc['river_and_shore_stations']
    route=doc['itinerary']
    assert len(route)%2==0
    first,back=route[:len(route)//2],route[len(route)//2:]
    assert [(r['reach'],r['station_direction']) for r in first]==[(r['reach'],-r['station_direction']) for r in reversed(back)]
    for i,r in enumerate(route):
        assert r['reach']!='north1'
        if i:
            np.testing.assert_allclose(route[i-1]['to_native_yx_stage'],r['from_native_yx_stage'],atol=2e-8,rtol=0)
    assert sum(r['reach']=='north2' for r in route)==4
    # The previous area/mean-velocity-only test must reproduce on the unchanged southern bed.
    old=load_json(HERE.parent/'wy27/flow_r1/out/CARGO_FLOW.json')
    assert abs(old['discharge_at_limiting_trial_mean_current_m3_s']-doc['controls']['south']['resolved_mean_current_limit_m3s'])<1e-7
    scenario=historical(data,doc,store)
    turns=verify_turns(store,data,load_json(store/turnidx))
    record=dict(status='PASS',control_index=idx,control_sha256=file_identity(store/idx)['sha256'],
                terminal_turns_index=turnidx,terminal_turns_sha256=file_identity(store/turnidx)['sha256'],
                independently_checked_stations=count,relative_integral_error=worst,leg_changes=len(route)-1,
                reference_round_trip_km=doc['itinerary_reference_distance_km'],
                two_ship_clear_width_m=doc['two_passing_envelope_m'],
                route_min_depth_m=min(doc['minimum_observed_depth_m'],min(v['minimum_turn_depth_m'] for v in turns.values())),
                widest_required_vessel_m=9.144,historical_saral_sensitivity=scenario,terminal_turns=turns,
                actual_seasonal_operation_verified=False,registry_sha256=declared.record()['registry_sha256'],
                verifier=file_identity(Path(__file__)))
    path=args.work/'checked.json'
    save(path,record)
    dest='restart/inland/cargo-round-trip-verified-v1.json'
    summary=dict(control_index=idx,turnaround_index=turnidx,verification=dest,stations=count,
                 route_reference_length_km=record['reference_round_trip_km'],turns_checked=list(turns),
                 minimum_measured_depth_m=record['route_min_depth_m'],hydrodynamic_acceptance=False)
    seal=publish_files(store,'cargo-round-trip-verified-v1',{dest:path},summary,policy,args.work)
    save(args.out/'CHECK.json',dict(**record,release=seal))


if __name__=='__main__':
    dispatch(main)
