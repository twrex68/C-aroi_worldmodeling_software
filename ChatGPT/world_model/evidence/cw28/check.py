"""Verify the complete external Carrand corridor, turn geometry, swept native footprint and two shore links."""
import argparse
import math
import os
from pathlib import Path
import tempfile
import time
import traceback

import numpy as np

from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity, load_json
from build import E, HERE, FRAME, POLICY, save


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(POLICY);store=Path(policy['destination'])
    status=load_json(HERE/'build_r1/out/BUILD.json')
    release=store/status['release']
    assert file_identity(release)['sha256']==status['release_sha256']
    files=load_json(release)['files']
    assert len(files)==4
    for rel,identity in files.items():
        assert file_identity(store/rel)==identity
    meta=load_json(store/'restart/inland/carrand-passage-v1.json')
    assert meta['numeric_index_source']==declared.record()['registry_sha256']
    controls=load_json(E.parent/'profiles/lp_d109_water_and_high_plains_v1.json')
    signedbed=controls['lakes']['carrand']['bed_payload']
    assert file_identity(data/signedbed['path'])==meta['source_bed_identity']
    assert signedbed['sha256']==meta['source_bed_identity']['sha256']
    from world_model.lp_waterway import WIDTH_APPROVAL
    approval=load_json(E.parent.parents[1]/WIDTH_APPROVAL['path'])
    geometry=load_json(E.parent.parents[1]/approval['amended_control']['path'])['basis_inputs']['carrand']
    doc=load_json(E.parent.parents[1]/geometry['path'])
    assert doc['payload']==signedbed
    origin=np.asarray(doc['origin_native_yx'])
    bed=np.full(doc['shape'],np.nan)
    with np.load(data/signedbed['path']) as z:
        bed[z['cell_y'],z['cell_x']]=z['depth_m']
    source=load_json(store/'drainage/inland/carrand-native-transit.json')
    vertices=np.asarray(source['signed_native_waypoints_yx'])
    frame=NativeTransform.from_json(data/FRAME)
    R=meta['radius_m']
    assert R==10512070. and np.array_equal(vertices,meta['source_waypoints'])
    xyz=np.asarray(frame.latlon(*vertices.T)).T
    step=np.diff(xyz,axis=0)
    lens=R*np.radians(np.abs(step[:,0])+np.abs(step[:,1])*np.cos(np.radians(xyz[:-1,0])))
    chain=np.r_[0.,np.cumsum(lens)]
    np.testing.assert_allclose(chain[-1],source['route_length_km']*1000,rtol=0,atol=.00001)
    y, x = vertices.T
    distinct=set()
    for (ya,xa),(yb,xb) in zip(vertices,vertices[1:]):
        assert ya==yb or xa==xb
        if ya==yb:
            distinct.update((ya,k) for k in range(min(xa,xb),max(xa,xb)+1))
        else:
            distinct.update((k,xa) for k in range(min(ya,yb),max(ya,yb)+1))
    assert len(distinct)==source['cells']==1275
    path=np.asarray(sorted(distinct))
    depths=bed[tuple((path-origin).T)]
    assert np.isfinite(depths).all() and depths.min()>=5.
    # Great-circle distance from the most poleward centre to the nearest meridian;
    # use the poleward cell face latitude to cover every point of a traversed meridian or parallel.
    north,_=frame.latlon(min(y)-.5,min(x))
    lat0,lon0=frame.latlon(y[0],x[0])
    lat1,lon1=frame.latlon(y[0]+1,x[0]+1)
    y_scale=R*np.radians(abs(lat1-lat0))
    dlon=np.radians(abs(lon1-lon0))
    x_half=R*np.arcsin(np.cos(np.radians(north))*np.sin(dlon/2))
    radius_guarantee=min(.5*y_scale,x_half)
    assert abs(radius_guarantee-source['minimum_qualified_corridor_halfwidth_m']) < 1.e-6
    pitch=50.
    scale=lambda lat: np.column_stack((np.full(np.atleast_1d(lat).shape,y_scale),R*dlon*np.cos(np.radians(np.atleast_1d(lat)))))
    strips={}
    maxdeptherr=0.
    total_points=0
    for name in ('sections','turn-arcs','turn-disks'):
        with np.load(store/f'water/inland/carrand-passage/{name}.npz') as z:
            f={k:z[k] for k in z.files}
        p=np.stack((f['native_y'],f['native_x']),axis=-1)
        addresses=np.floor(p+.5).astype(int)
        assert set(map(tuple,addresses.reshape(-1,2))).issubset(distinct)
        pos=addresses-origin
        depth=bed[pos[...,0],pos[...,1]]
        np.testing.assert_array_equal(f['stage_m'],np.full_like(depth,914.4))
        np.testing.assert_array_equal(f['signed_native_depth_m'],depth)
        np.testing.assert_array_equal(f['bed_m'],914.4-depth)
        maxdeptherr=max(maxdeptherr,float(np.max(abs(f['stage_m']-f['bed_m']-depth))))
        assert (depth>=5.).all()
        total_points+=depth.size
        strips[name]=(p,f)
    main,sections=strips['sections']
    stations=sections['chainage_m']
    test_indices=np.searchsorted(chain,stations,side='right')-1
    test_indices=test_indices.clip(0,len(lens)-1)
    t=((stations-chain[test_indices])/lens[test_indices]).clip(0,1)
    expected=xyz[test_indices]+t[:,None]*step[test_indices]
    truth=np.asarray(frame.latlon(main[:,1,0],main[:,1,1])).T
    np.testing.assert_allclose(expected,truth,atol=1.e-10,rtol=0)
    widths=np.linalg.norm((main[:,2]-main[:,0])*scale(truth[:,0]),axis=1)
    np.testing.assert_allclose(widths,np.full(len(widths),100.),rtol=0,atol=1.e-7)
    np.testing.assert_allclose(stations,np.minimum(np.arange(math.ceil(chain[-1]/pitch)+1)*pitch,chain[-1]),rtol=0,atol=1.e-5)
    assert np.linalg.norm(main[0,1]-vertices[0])<1.e-7 and np.linalg.norm(main[-1,1]-vertices[-1])<1.e-7
    arcs,af=strips['turn-arcs']
    disks,df=strips['turn-disks']
    worst_radius=0.;nearest=1.e10
    tangent_endpoints={}
    for row in meta['turns']:
        i=row['vertex']
        v=np.asarray(row['native_yx'])
        scales=scale(xyz[i,0])[0]
        curve=(arcs[af['vertex']==i]-v)*scales
        patch=(disks[df['vertex']==i]-v)*scales
        centre=np.asarray(row['turn_centre_local_south_east_m'])
        radius=row['radius_m']
        assert np.allclose(np.linalg.norm(curve[:,1]-centre,axis=1),radius,atol=1.e-7,rtol=0)
        np.testing.assert_allclose(np.linalg.norm(curve[:,2]-curve[:,0],axis=1),100.,rtol=0,atol=1.e-7)
        # Every possible unsampled point of the arc, plus either hull and separation,
        # lies in the native vertex cell. Bound with tangent retreat and half-width analytically.
        bound=row['tangent_length_m']+50.
        assert bound <= row['supported_maneuver_disk_radius_m'] < radius_guarantee
        assert np.max(np.linalg.norm(curve,axis=-1))<=bound+1.e-6
        worst_radius=max(worst_radius,bound)
        nearest=min(nearest,radius_guarantee-bound)
        assert np.max(np.linalg.norm(patch,axis=1))<=row['supported_maneuver_disk_radius_m']+1.e-6
        assert np.all(np.floor(disks[df['vertex']==i]+.5).astype(int)==v)
        if i in (0,len(vertices)-1):
            tangent_endpoints[i]=curve[0 if i==0 else -1,1]
    # Compare the tangent cutback with a true fractional position on each published approach.
    handoffs={}
    for i,key in ((0,'northern_approach'),(len(vertices)-1,'southern_approach')):
        link=meta[key]
        assert file_identity(store/link['file'])['sha256']==link['sha256']
        scales=scale(xyz[i,0])[0]
        with np.load(store/link['file']) as track:
            mid=len(track['offset_m'])//2
            s=track['chainage_m']
            last=s[-1]
            retreat=meta['turns'][i]['tangent_length_m']
            target=last-retreat
            delta=(np.array([np.interp(target,s,track[k][:,mid]) for k in ('native_y','native_x')])-vertices[i])*scales
            indices=np.where(s>=target)[0]
            assert (track['named_lake_id'][indices,mid-1:mid+2]==1).all()
            np.testing.assert_array_equal(track['stage_m'][indices,mid-1:mid+2],np.full((len(indices),3),914.4))
            residual=float(np.linalg.norm(delta-tangent_endpoints[i]))
            assert residual<.5
            handoffs[key]=dict(tangent_position_error_m=residual,verified_join_samples=3*len(indices),
                cutback_on_external_reach_m=retreat,stage_m=914.4)
    h=float(math.hypot(24.384,9.144)); b=9.144
    required=2*h+3*b
    assert abs(required-source['two_ship_envelope_m'])<1.e-9
    assert required<100. and worst_radius<radius_guarantee
    result=dict(status='PASS',native_cells=len(distinct),positions=len(stations),water_bed_positions_read=total_points,
        turn_geometry_count=len(meta['turns']),minimum_signed_depth_m=float(depths.min()),stage_m=914.4,
        full_reference_length_km=chain[-1]/1000.,straight_width_m=100.,cargo_geometry_width_m=required,
        two_lanes_each_width_m=50.,controlled_native_halfwidth_m=radius_guarantee,
        maximum_swept_local_radius_including_lane_m=worst_radius,minimum_additional_native_turn_clearance_m=nearest,
        maximum_saved_stage_minus_bed_depth_error_m=maxdeptherr,shore_connections=handoffs,
        release=status['release'],release_sha256=status['release_sha256'],
        source_resolution='Every water-height/bed lookup verified against signed native Carrand bed; 50 m navigation stations, turn controls and stage are mapped here, independent 50 m lake bathymetry is not established.')
    args.work.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.work) as tmp:
        path=Path(tmp)/'verification.json'
        save(path,result)
        for attempt in range(60):
            try:
                receipt=publish(store,'carrand-passage-verified-v1',{'restart/inland/carrand-passage-verification.json':(path,file_identity(path))},
                    dict(kind='continuous two-ship passage over signed native lake bed',reference_length_km=result['full_reference_length_km'],
                         controlled_width_m=100.,native_minimum_depth_m=result['minimum_signed_depth_m']),policy,args.work)
            except OSError as exc:
                if getattr(exc,'winerror',None) not in (32,33) or attempt==59:
                    raise
                time.sleep(.2)
            else:
                break
    save(args.out/'CHECK.json',dict(**result,verification_release=receipt['manifest'],verification_sha256=receipt['sha256']))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
