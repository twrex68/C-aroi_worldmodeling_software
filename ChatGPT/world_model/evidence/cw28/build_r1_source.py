"""Map the signed native Carrand passage at 50 m and supply continuous turns to both shore fairways."""
import argparse
import math
import os
from pathlib import Path
import sys
import tempfile
import traceback

import numpy as np

from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_waterway import load_course
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from world_model.lp_production_store import publish

HERE=Path(__file__).resolve().parent
E=HERE.parent
POLICY=E/'rg28/EXTERNAL_RETENTION.json'
FRAME='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
OFFSETS=np.array([-50.,0.,50.])
TURN_RADIUS=150.
STAGE=914.4


def save(path, obj):
    import json
    path.write_text(json.dumps(obj, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def scale(transform, y):
    lat,_=transform.latlon(y,np.zeros_like(y))
    dy,dx=transform.step_km(lat)
    shape=np.broadcast(dy,dx,y).shape
    return np.stack([np.broadcast_to(dy,shape),np.broadcast_to(dx,shape)],axis=-1)*1000.


def left(v):
    return np.stack([-v[...,1],v[...,0]],axis=-1)


def unit(v):
    return v / np.linalg.norm(v,axis=-1,keepdims=True)


def turn(p,q,radius):
    """Round two known vessel bearings by the tangent circular arc in local metre coordinates."""
    cross=float(p[0]*q[1]-p[1]*q[0])
    theta=math.atan2(cross,float(p@q))
    retreat=radius*math.tan(abs(theta)/2.)
    n=max(1,math.ceil(radius*abs(theta)/50.))
    angles=np.linspace(0.,theta,n+1)
    direction=np.cos(angles)[:,None]*p+np.sin(angles)[:,None]*left(p)
    signed_r=np.sign(theta)*radius
    circle=-retreat*p+signed_r*left(p)
    center=circle-signed_r*left(direction)
    rail=center[:,None,:]+left(direction)[:,None,:]*OFFSETS[None,:,None]
    np.testing.assert_allclose(center[[0,-1]],np.stack([-retreat*p,retreat*q]),atol=1.e-9)
    return rail, radius*abs(angles),retreat,float(theta),circle


def join(store, index, name, stage):
    entry=index['reaches'][name]['chunks'][-1]
    release=store/entry['release']
    assert file_identity(release)['sha256']==entry['release_sha256']
    tag=load_json(release)['files'][entry['file']]
    path=store/entry['file']
    assert file_identity(path)==tag
    with np.load(path) as z:
        mid=np.flatnonzero(z['offset_m']==0).item()
        # In both external reaches the southern or northern approach runs toward the interior route endpoint.
        centers=np.column_stack([z[k][-2:,mid] for k in ('native_y','native_x')])
        rails=np.column_stack([z[k][-1,mid-1:mid+2] for k in ('native_y','native_x')])
        assert np.all(z['named_lake_id'][-1,mid-1:mid+2]==1)
        np.testing.assert_array_equal(z['stage_m'][-1,mid-1:mid+2],np.full(3,stage))
    return centers,rails,dict(file=entry['file'],sha256=tag['sha256'],final_station=int(entry['stations'][1]-1))


def bedgrid(data):
    course=load_course(data)
    (y0,x0),shape,path=course.lakes['carrand']
    grid=np.full(shape,np.nan)
    with np.load(path) as a:
        grid[a['cell_y'],a['cell_x']]=a['depth_m']
    assert course.stages['carrand']==STAGE
    return np.array([y0,x0]),grid,file_identity(path),course


def sound(points,origin,lake):
    keys=np.floor(points+.5).astype(int)-origin
    assert (keys>=0).all() and (keys<lake.shape).all()
    depth=lake[keys[...,0],keys[...,1]]
    assert np.isfinite(depth).all() and (depth>=5.).all()
    return dict(native_y=points[...,0],native_x=points[...,1],stage_m=np.full(depth.shape,STAGE),
                bed_m=STAGE-depth,signed_native_depth_m=depth)


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(POLICY); store=Path(policy['destination'])
    original=E/'nf27/interior_r1/out/CARRAND.json'
    route=store/'drainage/inland/carrand-native-transit.json'
    assert file_identity(route)==file_identity(original)
    doc=load_json(route)
    oldidx=store/'restart/inland/index.json'
    oldrel=load_json(store/'releases/inland-water-network-v1.json')
    assert file_identity(oldidx)==oldrel['files']['restart/inland/index.json']
    network=load_json(oldidx)
    assert doc['water_surface_m']==STAGE
    transform=NativeTransform.from_json(data/FRAME)
    assert transform.t['rotation_deg']==0. and not transform.reflect
    origin,lake,bed_id,course=bedgrid(data)
    verts=np.asarray(doc['signed_native_waypoints_yx'],int)
    seg=np.diff(verts,axis=0)
    assert np.all(np.count_nonzero(seg,axis=1)==1)
    delta=seg*scale(transform,verts[:-1,0])
    length=np.linalg.norm(delta,axis=1)
    bearing=unit(delta)
    chain=np.r_[0.,np.cumsum(length)]
    np.testing.assert_allclose(chain[-1],doc['route_length_km']*1000,atol=1.e-4,rtol=0)
    cells=[verts[0]]
    for vertex,step in zip(verts[:-1],seg):
        cells.extend(vertex+np.arange(1,np.abs(step).sum()+1)[:,None]*np.sign(step))
    cells=np.asarray(cells)
    assert len(cells)==doc['cells']==1275
    signed=sound(cells,origin,lake)['signed_native_depth_m']
    assert signed.min()==doc['minimum_signed_depth_m']
    station=np.minimum(np.arange(math.ceil(chain[-1]/50)+1)*50.,chain[-1])
    index=np.searchsorted(chain[1:],station,side='right').clip(0,len(seg)-1)
    frac=(station-chain[index])/length[index]
    center=verts[index]+frac[:,None]*seg[index]
    yx=center[:,None,:]+(left(bearing[index])[:,None,:]*OFFSETS[None,:,None]/scale(transform,center[:,0])[:,None,:])
    fields=sound(yx,origin,lake)
    fields.update(chainage_m=station,offset_m=OFFSETS,segment=index.astype(np.uint16))
    north,nrails,jn=join(store,network,'shore0',STAGE)
    south,srails,js=join(store,network,'south',STAGE)
    np.testing.assert_allclose([north[-1],south[-1]],verts[[0,-1]],atol=1.e-7,rtol=0)
    vertex_scale=scale(transform,verts[:,0])
    # Traversal here is north to south. The southern published strip runs in the opposite direction.
    begin=unit((north[-1]-north[-2])*vertex_scale[0])
    end=unit((south[-2]-south[-1])*vertex_scale[-1])
    previous=np.vstack((begin,bearing))
    following=np.vstack((bearing,end))
    turn_rows=[]; turn_ids=[]; turn_dist=[]; info=[]; disks=[]; sides=[]; local_points=[]
    for i,vertex in enumerate(verts):
        rail,arcs,retreat,angle,origin_m=turn(previous[i],following[i],TURN_RADIUS)
        assert retreat < (min(length[max(0,i-1):min(len(length),i+1)])/2)
        rail=rail/vertex_scale[i]+vertex
        turn_rows.append(rail)
        turn_dist.extend(arcs)
        turn_ids.extend([i]*len(arcs))
        corner_radius=retreat+50.
        assert corner_radius < doc['minimum_qualified_corridor_halfwidth_m']
        half=math.ceil((corner_radius+50.)/50.)*50
        pos=np.arange(-half,half+1,50.)
        sy,sx=np.meshgrid(pos,pos,indexing='ij')
        keep=np.hypot(sy,sx)<=half
        patch=np.column_stack((sy[keep],sx[keep]))
        disks.append(vertex+patch/vertex_scale[i]);sides.extend([i]*len(patch));local_points.append(patch)
        info.append(dict(vertex=i,native_yx=vertex.tolist(),turn_rad=angle,tangent_length_m=retreat,
            radius_m=TURN_RADIUS,supported_maneuver_disk_radius_m=half,length_m=arcs[-1],
            turn_centre_local_south_east_m=origin_m.tolist(),incoming_unit_south_east=previous[i].tolist(),
            outgoing_unit_south_east=following[i].tolist()))
    arc_fields=sound(np.concatenate(turn_rows),origin,lake)
    arc_fields.update(vertex=np.asarray(turn_ids,np.uint16),turn_chainage_m=np.array(turn_dist),offset_m=OFFSETS)
    disk_fields=sound(np.concatenate(disks),origin,lake)
    disk_fields.update(vertex=np.asarray(sides,np.uint16),local_south_east_m=np.concatenate(local_points))
    for i,rails in ((0,nrails),(-1,srails)):
        assert np.max(np.linalg.norm((rails-verts[i])*vertex_scale[i],axis=1))<=51
        assert (sound(rails,origin,lake)['signed_native_depth_m']>=5.).all()
    assert all(r['supported_maneuver_disk_radius_m']<doc['minimum_qualified_corridor_halfwidth_m'] for r in info)
    required=doc['two_ship_envelope_m']; envelope=required/2.
    assert envelope<50.
    # The complete 100 m corridor and its rounded turns fit inside the signed water cells:
    # a straight rail is at most 50 m from its line. Each arc and rail fits within its labelled vertex's own footprint.
    assert min(length)>2*max(r['tangent_length_m'] for r in info[1:-1])
    coverage=dict(native_route_length_m=chain[-1],native_cells=len(cells),positions=len(station),
        ordinary_interval_m=50.,final_interval_m=station[-1]-station[-2],strip_width_m=100.,lake_stage_m=STAGE,
        minimum_signed_depth_m=signed.min(),turn_vertices=len(verts),interior_bends=len(verts)-2,
        turn_arc_cross_sections=len(turn_ids),turn_disk_samples=len(sides),construction_turn_radius_m=TURN_RADIUS,
        maximum_disk_radius_m=max(r['supported_maneuver_disk_radius_m'] for r in info),
        conservative_native_halfwidth_m=doc['minimum_qualified_corridor_halfwidth_m'],
        two_ship_trial_envelope_m=required,depth_test_m=5.,source_bed_identity=bed_id,
        checks='Current and vessel manoeuvring physics remain unmodelled. Branch-specific source depths repeat on their native cells.',
        source_route_sha256=file_identity(route)['sha256'],northern_approach=jn,southern_approach=js)
    args.work.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.work) as temp:
        folder=Path(temp)
        files={}
        for name,obj in [('sections',fields),('turn-arcs',arc_fields),('turn-disks',disk_fields)]:
            path=folder/(name+'.npz')
            np.savez_compressed(path,**obj)
            files['water/inland/carrand-passage/'+path.name]=(path,file_identity(path))
        restart=dict(schema='lp-carrand-signed-passage-v1',**coverage,
            coordinate_reference='LP native sample centres, coordinates [row,column]. Plate carree on the Cëaroi sphere.',
            radius_m=course.radius_m,affine_native_xy_to_lonlat=list(course.affine),centreline='Traverse from the terminal centre of shore0 to the terminal centre of the Saral–Carrand published strip. Waypoints are connected along native parallels and meridians.',
            turn_geometry='Round the recorded corners along the tangent arcs. Start the north and south turn before reaching their common centre where required; the turn centre and grid are in local south/east metres.',
            sampled_surface='Exact 914.4 m water. Depth is the signed native-cell lake depth looked up at each mapped 50 m position; there is no within-cell interpolation or generated fine lake floor.',
            numeric_index_source=declared.record()['registry_sha256'],source_waypoints=verts.tolist(),turns=info)
        path=folder/'passage.json';save(path,restart)
        files['restart/inland/carrand-passage-v1.json']=(path,file_identity(path))
        result=publish(store,'carrand-passage-50m-v1',files,
            dict(kind='georeferenced 50 m passage over signed native lake bed',stations=len(station),turns=len(verts),
                 stage_m=STAGE,source='Wuran/Osul/Carrand northern shore',end='Saral–Carrand terminal'),policy,args.work)
    save(args.out/'BUILD.json',dict(status='PASS',**coverage,release=result['manifest'],release_sha256=result['sha256']))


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
