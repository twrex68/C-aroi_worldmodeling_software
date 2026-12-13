"""Connect a georeferenced cargo-vessel turnaround to each round-trip terminal."""
import math
import os
from pathlib import Path

import numpy as np

from world_model.lp_north_confluence import TangentPlane
from world_model.lp_named_lake_controls import LAKE_IDS
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from extension import HERE, POLICY, dispatch, input_strip, publish_files, save

PORTS = {'osul':('shore2',-1), 'wuran':('shore3',-1), 'saral':('south',0)}
RADIUS = 150.
HALF_LANE = 50.
PITCH = 25.


def arrival_bearing(plane, previous):
    xy,_ = plane.project(*previous)
    return -xy / np.linalg.norm(xy)


def construct(direction, mirror):
    """Forward circular arcs, returning to the arrival point on its reverse heading."""
    psi = math.atan2(direction[1], direction[0])
    origin = np.zeros(2)
    rows, stations, arc_ids = [], [], []
    length = 0.
    for arc_number, degrees in enumerate((60., -300., 60.)):
        turn = math.radians(mirror*degrees)
        curv_radius = math.copysign(RADIUS, turn)
        angles = np.linspace(psi, psi+turn, math.ceil(RADIUS*abs(turn)/PITCH)+1)
        if arc_number:
            angles = angles[1:]
        left = np.stack([-np.sin(angles),np.cos(angles)],axis=1)
        circle = origin + curv_radius*np.array([-math.sin(psi),math.cos(psi)])
        mid = circle - curv_radius*left
        rows.extend(mid[:,None,:]+left[:,None,:]*np.linspace(-HALF_LANE,HALF_LANE,5)[None,:,None])
        stations.extend(length+RADIUS*abs(angles-psi))
        arc_ids.extend([arc_number]*len(angles))
        length += RADIUS*abs(turn)
        origin = mid[-1]
        psi += turn
    result = np.array(rows)
    np.testing.assert_allclose(result[[0,-1],2],0.,atol=1e-9)
    np.testing.assert_allclose(result[0],result[-1,::-1],atol=1e-8)
    assert np.dot([math.cos(psi), math.sin(psi)],direction) < -1 + 1e-12
    assert max(np.diff(stations)) <= PITCH+1e-8
    return result,np.asarray(stations),np.asarray(arc_ids)


def cover_cells(plane, centre, cover_radius):
    """Enclose each spherical cap in geographic bounds, then in native cell indexes.

    A gnomonic local segment cannot shorten projected distances. At <=25 m arc
    spacing every centre on the continuous curve is <=12.5 m from a station.
    A 62.5 m spherical cap therefore contains its part of the 100 m wide corridor.
    """
    y,x = plane.native(*centre.T)
    t = plane.affine
    phi = np.radians(t[3]+t[4]*x+t[5]*y)
    alpha = cover_radius/plane.radius
    dlat = np.degrees(alpha)
    dlon = np.degrees(np.arcsin(np.sin(alpha)/np.cos(phi)))
    det = abs(t[1]*t[5]-t[2]*t[4])
    dx = (abs(t[5])*dlon+abs(t[2])*dlat)/det
    dy = (abs(t[4])*dlon+abs(t[1])*dlat)/det
    cells=set()
    for yy,xx,ey,ex in zip(y,x,dy,dx):
        lo,hi = np.floor([yy-ey+.5, yy+ey+.5]).astype(int)
        left,right = np.floor([xx-ex+.5, xx+ex+.5]).astype(int)
        cells.update((r,c) for r in range(lo,hi+1) for c in range(left,right+1))
    return np.asarray(sorted(cells),dtype=np.int32)


def lake_source(data, lake):
    d109 = load_json(HERE.parents[1]/'profiles/lp_d109_water_and_high_plains_v1.json')
    lake_ctrl=d109['lakes'][lake]
    relative=load_json(HERE.parents[3]/d109['approved_relative_beds']['path'])
    approved=next(row for row in relative['accepted_lakes'] if row['lake']==lake)
    assert approved['payload']==lake_ctrl['bed_payload']
    meta=load_json(HERE.parents[3]/approved['control']['path'])
    assert file_identity(data/approved['payload']['path'])['sha256']==approved['payload']['sha256']
    z=np.full(meta['shape'],np.nan)
    with np.load(data/approved['payload']['path']) as b:
        z[b['cell_y'],b['cell_x']]=b['depth_m']
    return np.array(meta['origin_native_yx']), z, lake_ctrl['design_surface_m'], approved['payload']


def main(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(POLICY)
    store=Path(policy['destination'])
    index=load_json(store/'restart/inland/index.json')
    outputs, records = {}, {}
    for name,(reach,point) in PORTS.items():
        chunk=index['reaches'][reach]['chunks'][point]
        geo=load_json(store/f'restart/inland/{reach}/grid.json')
        with input_strip(store,chunk) as c:
            mid=len(c['offset_m'])//2
            port=np.array([c[k][point,mid] for k in ('native_y','native_x')])
            near=-2 if point==-1 else 1
            prev=np.array([c[k][near,mid] for k in ('native_y','native_x')])
            assert c['named_lake_id'][point,mid]==LAKE_IDS[name]
            stage=float(c['stage_m'][point,mid])
        origin, bath, signed_stage, src=lake_source(data,name)
        assert stage==signed_stage
        plane=TangentPlane(geo['affine_native_centers_to_lonlat'],geo['planet_radius_m'],port)
        arrival=arrival_bearing(plane,prev)
        # Either turning direction is operationally available. Prefer the
        # better minimum under-keel depth if both continuous corridors fit.
        options=[]
        for mirror in (1,-1):
            xy, chain, arc = construct(arrival,mirror)
            cells=cover_cells(plane,xy[:,2],HALF_LANE+PITCH/2)
            local=cells-origin
            if (local<0).any() or (local>=bath.shape).any():
                continue
            sounding=bath[tuple(local.T)]
            if np.isfinite(sounding).all() and sounding.min()>=5.:
                options.append((float(sounding.min()),mirror,xy,chain,arc,cells))
        if not options:
            raise ValueError(f'{name} needs a different step into the signed lake before its turn')
        depth,mirror,xy,chain,arc,cells=max(options,key=lambda op:op[0])
        y,x=plane.native(xy[:,:,0],xy[:,:,1])
        iy,ix=np.floor(y+.5).astype(int)-origin[0],np.floor(x+.5).astype(int)-origin[1]
        depths=bath[iy,ix]
        assert np.isfinite(depths).all() and depths.min()>=depth
        file=args.work/(name+'.npz')
        np.savez_compressed(file,native_y=y,native_x=x,station_m=chain,arc=arc,offset_m=np.linspace(-50.,50.,5),
                            stage_m=np.full_like(y,stage),bed_m=stage-depths,source_cells_yx=cells)
        target=f'water/inland/turnarounds-v1/{name}.npz'
        outputs[target]=file
        records[name]=dict(file=target,reach=reach,approach_chunk=chunk,point=point,stage_m=stage,source_bed=src,
                           incoming_unit_east_north=arrival.tolist(),terminal_native_yx=port.tolist(),
                           source_cell_count=len(cells),minimum_depth_m=depth,arc_m=float(chain[-1]),stations=len(chain),
                           signed_arcs_deg=[mirror*60.,-mirror*300.,mirror*60.])
    meta=args.work/'turns.json'
    doc=dict(schema='lp-inland-roundtrip-turnarounds-v1',ports=records,turn_radius_m=RADIUS,
             route_width_m=100.,maximum_station_interval_m=PITCH,proof_cap_radius_m=HALF_LANE+PITCH/2,
             vessel='Two 80 by 30 ft cargo hulls under the adopted passing allowance fit across 100 m.',
             geometry='Forward 60, 300, 60 degree opposite-handed circular turns return to the exact terminal on the reverse heading. A loaded vessel must be capable of a 150 m turn radius; numerical geometry verifies available water space.',
             producer=file_identity(Path(__file__)),registry_sha256=declared.record()['registry_sha256'])
    save(meta,doc)
    dest='restart/inland/cargo-turnarounds-v1.json'
    outputs[dest]=meta
    receipt=publish_files(store,'cargo-turnarounds-v1',outputs,dict(index=dest,ports=list(records),turn_radius_m=RADIUS,
                          minimum_depth_m=min(v['minimum_depth_m'] for v in records.values())),policy,args.work)
    save(args.out/'TURNS.json',dict(index=dest,release=receipt,ports=records))


if __name__=='__main__':
    dispatch(main)
