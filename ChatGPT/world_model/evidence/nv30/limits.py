"""Build conditional two-lane discharge limits and a physically joined round-trip itinerary."""
import math
import os
from pathlib import Path

import numpy as np

from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from extension import HERE, POLICY, dispatch, input_strip, publish_files, save


# Reach directions follow their stored station numbering. The required Osul
# visit goes up and comes back down its tributary before proceeding to Carrand.
OUTBOUND = [('shore3', -1), ('north3', 1), ('north2', -1), ('shore2', 1),
            ('shore2', -1), ('north2', 1), ('north4', 1), ('north0', -1),
            ('shore0', 1), ('carrand', 1), ('south', -1)]


def hydraulics(depth, offset):
    """Depth-averaged lane speeds per unit Q under equal lateral roughness.

    With a broad subdivided section and locally parallel flow, the strip
    velocity is proportional to depth**(2/3). Normalize to conserve Q. Integrate
    the linearly interpolated depths rather than inventing a thickness at a
    masked margin. Disconnected pools cannot carry the centre channel's flow.
    """
    centre = np.where(offset == 0)[0].item()
    connected = np.isfinite(depth) & (depth>0.)
    connected[:,centre:] = np.logical_and.accumulate(connected[:,centre:],axis=1)
    connected[:,:centre+1] = np.logical_and.accumulate(connected[:,:centre+1][:,::-1],axis=1)[:,::-1]
    assert np.all(connected[:,centre-1:centre+2])
    h = np.where(connected,depth,0.)
    dx = np.diff(offset)
    pair = connected[:,:-1] & connected[:,1:]
    a, b = h[:,:-1], h[:,1:]
    area = (.5*(a+b)*dx*pair).sum(axis=1)
    # Gauss-Legendre integration handles flat beds and infinitesimal differences
    # without subtracting nearly equal powers. Eight nodes resolve sharp bank tapers.
    nodes, weights = np.polynomial.legendre.leggauss(8)
    integral = np.zeros_like(a)
    for t, w in zip(.5*(1+nodes), .5*weights):
        integral += w*((1-t)*a+t*b)**(5./3.)
    k = (integral*dx*pair).sum(axis=1)
    lane = h[:,centre-1:centre+2]
    lane_alpha = lane.max(axis=1)**(2./3.)/k
    assert np.isfinite(k).all() and (k>0.).all() and np.isfinite(lane_alpha).all()
    return area, k, lane_alpha, lane.min(axis=1), (connected[:,0]|connected[:,-1])


def main(args):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy = load_json(POLICY)
    store = Path(policy['destination'])
    base = load_json(store/'restart/inland/index.json')
    ext = load_json(store/'restart/inland/northern-flanks-v1.json')
    other = {(r['reach'],r['first']): r for r in ext['chunks']}
    nav = load_json(HERE.parents[1]/'profiles/lp_d111_inland_navigation_v1.json')
    boat = load_json(HERE.parent/'pc27/REFERENCE_BOAT.json')['proposed_operating_case']
    cargo = nav['cargo_passing']
    width = 2*math.hypot(cargo['maximum_length_m'],cargo['maximum_beam_m'])+3*cargo['maximum_beam_m']
    assert width<100 and cargo['minimum_simultaneous_vessels']==2
    budget = (boat['through_water_cruise_km_h']-boat['minimum_upstream_progress_km_h'])/3.6
    assert abs(budget-5./3.) < 1e-12
    summaries, ends, sources, timeline = {}, {}, {}, {}
    all_rows = 0
    for name, record in base['reaches'].items():
        tables = []
        for chunk in record['chunks']:
            with input_strip(store, chunk) as central:
                depth = central['stage_m']-central['bed_m']
                off = central['offset_m']
                middle = len(off)//2
                centre = np.column_stack([central['native_y'][:,middle],central['native_x'][:,middle],central['stage_m'][:,middle]])
                chain = central['chainage_m']
                if name not in ends:
                    ends[name]=[centre[0].tolist(),None]
                ends[name][1] = centre[-1].tolist()
            outer = other.get((name,chunk['stations'][0]))
            if outer:
                manifest = store/outer['release']
                assert file_identity(manifest)['sha256']==outer['sha256']
                assert file_identity(store/outer['file'])==load_json(manifest)['files'][outer['file']]
                with np.load(store/outer['file']) as z:
                    dz = z['stage_m']-z['bed_m']
                    depth = np.column_stack([dz[:,:60],depth,dz[:,62:]])
                    off = np.r_[z['offset_m'][:60],off,z['offset_m'][62:]]
            assert (np.diff(off)==50).all()
            area, k, alpha, draft, edge = hydraulics(depth,off)
            tables.append(np.column_stack((chain,centre,area,k,alpha,draft,edge)))
        t = np.vstack(tables)
        assert len(t) == record['stations']
        all_rows += len(t)
        filename = args.work/(name+'.npz')
        keys = ('chainage_m','native_y','native_x','level_m','section_area_m2','integral_h5_3','lane_m_s_per_m3_s',
                'min_central_depth_m','connected_water_reaches_sample_edge')
        np.savez_compressed(filename, **{key:(t[:,i].astype(bool) if i==8 else t[:,i]) for i,key in enumerate(keys)})
        target = f'drainage/inland/traffic-v1/{name}.npz'
        sources[target] = filename
        cap = budget/t[:,6]
        weakest=int(np.argmin(cap))
        summaries[name] = dict(file=target, stations=len(t), chainage_m=float(t[-1,0]), at_trial_current_limit_m3s=float(cap[weakest]),
                        limiting_chainage_m=float(t[weakest,0]), limiting_native_yx=t[weakest,1:3].tolist(),
                        resolved_mean_current_limit_m3s=float(budget*t[:,4].min()),
                        minimum_central_depth_m=float(t[:,7].min()), lateral_bound_rows=int(t[:,8].sum()),
                        worst_lane_response_m_s_per_m3s=float(t[weakest,6]))
        timeline[name] = dict(length_m=float(t[-1,0]), stage_change_m=float(t[-1,3]-t[0,3]))
    assert all_rows==76078
    carr = load_json(store/'restart/inland/carrand-passage-verification.json')
    route_index=load_json(store/'restart/inland/carrand-passage-v1.json')
    with np.load(store/'water/inland/carrand-passage/sections.npz') as z:
        ends['carrand'] = [[float(z[k][i,1]) for k in ('native_y','native_x','stage_m')] for i in (0,-1)]
    timeline['carrand']=dict(length_m=carr['full_reference_length_km']*1000.,stage_change_m=0.)
    turn_min = math.inf
    turn_checks=[]
    for i in range(5):
        with np.load(store/f'water/inland/turns/{i}.npz') as z:
            d = z['stage_m']-z['bed_m']
            yy,xx=np.meshgrid(z['north_m'],z['east_m'], indexing='ij')
            use = np.hypot(yy,xx)<=125.
            assert np.isfinite(d[use]).all()
            val=float(d[use].min())
            turn_min=min(turn_min,val)
            turn_checks.append(dict(turn=i, level=float(z['stage_m'][use][0]),depth=val))
    itinerary=[]
    for label, steps in [('out',OUTBOUND),('back',[(k,-v) for k,v in reversed(OUTBOUND)])]:
        last = None
        for name,sign in steps:
            start,end = ends[name][::sign]
            if last is not None:
                np.testing.assert_allclose(last,start,rtol=0,atol=2e-8,
                                           err_msg=f'Unconnected cargo itinerary at {label} {name}')
            itinerary.append(dict(leg=label,reach=name,station_direction=sign,from_native_yx_stage=start,
                                  to_native_yx_stage=end,reference_length_m=timeline[name]['length_m']))
            last=end
    assert itinerary[0]['from_native_yx_stage']==itinerary[-1]['to_native_yx_stage']
    assert 'north1' not in {r['reach'] for r in itinerary}
    assert len(route_index['turns'])==218
    controlling = min((summaries[k]['at_trial_current_limit_m3s'], k) for k,_ in OUTBOUND if k!='carrand')
    summaries['carrand'] = dict(index='restart/inland/carrand-passage-v1.json',minimum_central_depth_m=carr['minimum_signed_depth_m'],
        flow_model='A lake crossing needs an independent wind, inflow and outflow circulation model.')
    min_z=min([r['minimum_central_depth_m'] for r in summaries.values()]+[turn_min])
    report = dict(schema='lp-cargo-operating-controls-v1',current_registry_sha256=declared.record()['registry_sha256'],
        source_files={n:file_identity(store/n)['sha256'] for n in ('restart/inland/index.json','restart/inland/northern-flanks-v1.json',
                  'restart/inland/carrand-passage-v1.json','restart/inland/carrand-passage-verification.json')},
        producer=file_identity(Path(__file__)), controls=summaries, itinerary=itinerary, mandatory_stops=['Wuran','Osul','Carrand','Saral','Carrand','Osul','Wuran'],
        boat_width_length_m=[cargo['maximum_beam_m'],cargo['maximum_length_m']],two_passing_envelope_m=width,
        through_water_trial_km_h=boat['through_water_cruise_km_h'],upstream_target_trial_km_h=boat['minimum_upstream_progress_km_h'],
        trial_opposing_current_m_s=budget, minimum_observed_depth_m=min_z, turn_depths=turn_checks, current_screen_reach=controlling[1],
        current_screen_discharge_m3s=controlling[0], river_and_shore_stations=all_rows,
        itinerary_reference_distance_km=sum(v['reference_length_m'] for v in itinerary)/1000,
        graph_distance_basis='Source guide chainages, before the small tangent cutbacks at turns. Return retraces outbound with Osul visited both ways.',
        hydraulic_basis='Parallel wide strips of equal roughness and common energy gradient. At specified Q, local depth-averaged u = Q multiplied by h^(2/3) / integral h^(5/3) dx. Central lane uses the largest sampled depth across its entire 100 m span. Additional connected water outside a sampled section can carry part of Q. No roughness calibration, bend acceleration, measured seasonal flow or dynamic ship model.',
        depth_basis='Five metres is the published trial of total water depth, including loaded draft and under-keel clearance. Four metres draft plus one metre clearance is an illustrative split. Signed native lake depths apply across Carrand.',
        input_pending=['Updated catchment and lake water balances on the actual separate channels, with seasonal release and tributary inflow.',
                       'Hydrodynamic validation of fairway and lake currents; cargo hull and propulsor response at the rated power/weight.'])
    doc=args.work/'traffic.json'
    save(doc,report)
    dest='restart/inland/cargo-operating-controls-v1.json'
    sources[dest]=doc
    summary=dict(index=dest, stations=all_rows, width_m=width, minimum_observed_depth_m=min_z,
                 limiting_reach=controlling[1], illustrative_limit_m3_s=controlling[0],
                 flanks='restart/inland/northern-flanks-v1.json',seasonal_operation_verified=False)
    release=publish_files(store,'cargo-operating-controls-v1',sources,summary,policy,args.work)
    save(args.out/'CONTROLS.json', dict(**summary, status='PASS',release=release))


if __name__ == '__main__':
    dispatch(main)
