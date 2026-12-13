"""Generate continuous 50 m entry-to-estuary bed and stage on the ruled northeastern drawn drainage."""
import os
from pathlib import Path

import numpy as np
from scipy import ndimage
from world_model.lp_district_window import grid_window, INPUTS
from world_model.obligations import declared
from world_model.safe_io import load_json, file_identity
from common import BASE, HERE, LAKE, NET, OLD, POLICY, SY, SX, dispatch, prior, write
from hydrology import fill


def extrapolate(field):
    ids=ndimage.distance_transform_edt(~np.isfinite(field),return_distances=False,return_indices=True)
    return field[tuple(ids)]


def triangles(field,y,x):
    i,j=np.floor(y).astype(int),np.floor(x).astype(int)
    u,v=y-i,x-j
    return ((1-np.maximum(u,v))*field[i,j] + np.maximum(u-v,0)*field[i+1,j]
            + np.maximum(v-u,0)*field[i,j+1] + np.minimum(u,v)*field[i+1,j+1])


def smooth(field,y,x):
    return ndimage.map_coordinates(field,np.stack(np.broadcast_arrays(y,x)),order=3,prefilter=False,mode='nearest')


def shape_bank(distance,undulation,curvature):
    """Saturating submerged bank profile. Convex bars remain shallower than the outsides of bends."""
    width=np.clip(950.+undulation*220.+curvature*130.,600.,1350.)
    t=np.clip(np.maximum(distance,6.)/width,0.,1.)
    return 1.-(1.-t)**2


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    with np.load(prior(store,'24-74-absolute-water-001',NET)) as f:
        yx=f['native_yx']; target=f['receiver_yx']; levels=f['water_surface_m']
    with np.load(prior(store,'northeastern-lake-complete-water-grade-controls-v1',LAKE)) as f:
        lakes=f['lake_yx']; approaches=f['channel_yx']; head=float(f['stations'][0,-1])
    with np.load(prior(store,'northeastern-river-24-74-estuary-v1',OLD)) as f:
        old_pos=f['source_yx']; old_receivers=f['receiver_yx']
        old_sy=f['fine_steps_y']; old_sx=f['fine_steps_x']; old_origin=f['native_origin_yx']
        old_lat=f['latitude'];old_lon=f['longitude']
        old_water=f['water_m'];old_bed=f['bed_m']
    sources=set(map(tuple,yx))
    ocean=np.array(sorted(set(map(tuple,target))-sources))
    all_nodes=np.vstack((yx,ocean))
    low=np.min(np.vstack((all_nodes,lakes)),axis=0)-6
    high=np.max(np.vstack((all_nodes,lakes)),axis=0)+7
    box=[*low.tolist(),*high.tolist()]
    declared.require_inside('lp',box,root=root)
    assert file_identity(root/INPUTS['partition'][0])['sha256']==INPUTS['partition'][1]
    cls=grid_window(root/INPUTS['partition'][0],'cls',box)
    local=tuple((yx-low).T); salt=tuple((ocean-low).T);lake=tuple((lakes-low).T)
    assert (cls[local]==3).all() and (cls[salt]==0).all()
    node=np.zeros(cls.shape,bool);node[local]=True
    oldset=np.zeros_like(node);oldset[tuple((old_pos-low).T)]=True;oldset[salt]=True
    raw=np.full(cls.shape,np.nan);raw[local]=levels;raw[salt]=0.;raw[lake]=head
    native_water=extrapolate(raw)
    with np.load(prior(store,'24-74-absolute-water-001',BASE)) as f:
        oy,ox=f['native_bbox_yx'][:2]
        ground=f['regional_ground_m'][box[0]-oy:box[2]-oy,box[1]-ox:box[3]-ox]
    plain=extrapolate(np.where(cls==12,ground,np.nan))
    frame=load_json(store/'restart/24-74/inland-bank/physical-frame.json')['frame']
    dy,dx=frame['dlat_deg'],frame['dlon_deg']
    lat0=old_lat[0]+(old_origin[0]*SY+old_sy[0])*dy
    lon0=old_lon[0]-(old_origin[1]*SX+old_sx[0])*dx
    origin=np.array([old_origin[0]*SY+old_sy[0],old_origin[1]*SX+old_sx[0]])
    known_centres=np.vstack((old_pos,ocean)); ii,jj=(known_centres*np.array([SY,SX])-origin).T
    known_depth=old_water[ii,jj]-old_bed[ii,jj]
    witness=np.array([2332,7104])*[SY,SX]-origin
    min_depth=(old_water-old_bed)[tuple(witness)]
    depth=np.maximum(min_depth,native_water-plain+30.)
    bed_native=native_water-depth
    bed_native[tuple((known_centres-low).T)]=old_bed[ii,jj]
    # Project only adjustable floors to a downstream-descending elevation. Apply this
    # before cross-section shaping so old coast and every centre-to-centre link agree.
    for ix in np.argsort(levels):
        p=tuple(yx[ix]-low);q=tuple(target[ix]-low)
        if not oldset[p]:
            fall=native_water[p]-native_water[q]
            bed_native[p]=max(bed_native[p],bed_native[q]+.05*fall)
        assert bed_native[p]>bed_native[q] and bed_native[p]<native_water[p],(yx[ix],target[ix])
    relative=extrapolate(np.where(node|oldset,native_water-bed_native,np.nan))
    water_source=cls<4
    row_m=10512070.*np.deg2rad(dy*SY)
    col_m=10512070.*np.deg2rad(dx*SX)*np.cos(np.deg2rad(lat0-yx[:,0].mean()*SY*dy))
    metric=(row_m,col_m)
    signed=(ndimage.distance_transform_edt(water_source,sampling=metric)
            -ndimage.distance_transform_edt(~water_source,sampling=metric))*.5
    # Cubic B-spline interpolation smooths the source map's pixel corners. Two correlated
    # shore fields avoid periodic bends. All positions use the same global source frame.
    rng=np.random.default_rng(3301)
    fields=[]
    for sigma in (2.2,5.5):
        n=ndimage.gaussian_filter(rng.normal(size=cls.shape),sigma)
        fields.append(n/max(n.std(),1.e-9))
    # Preserve each signed cell centre even on a one-cell tongue. Interpolate the
    # source distance exactly there, while bounding the residual bank displacement.
    shore_warp=270.*np.tanh((110.*fields[0]+70.*fields[1])/270.)
    signed_spline=ndimage.spline_filter(signed,order=3,mode='nearest')
    curvature=ndimage.gaussian_laplace(signed,1.1)/250.
    yy,xx=np.indices(cls.shape)
    native_cross=shape_bank(signed+smooth(shore_warp,yy,xx),smooth(fields[0],yy,xx),smooth(curvature,yy,xx))
    relative=extrapolate(np.where(node|oldset,relative/native_cross,np.nan))
    distance_old=ndimage.distance_transform_edt(~oldset)
    near_river=ndimage.binary_dilation(node,structure=np.ones((3,3)))
    domain=node|oldset|(near_river&(cls==12))
    coords=np.argwhere(domain)
    ids=np.full(cls.shape,-1,np.int32);ids[tuple(coords.T)]=np.arange(len(coords))
    contacts=np.array([[ids[coords[:,0]+a,coords[:,1]+b] for b in (-1,0,1)] for a in (-1,0,1)]).transpose(2,0,1).copy()
    water=np.full((len(coords),SY,SX),np.nan);bed=np.full_like(water,np.nan)
    old_blocks=oldset[tuple(coords.T)]
    sea_blocks=(cls[tuple(coords.T)]==0)
    yoff=(np.arange(SY)-SY//2)[None,:,None]/SY
    xoff=(np.arange(SX)-SX//2)[None,None,:]/SX
    for start in range(0,len(coords),64):
        selection=slice(start,start+64)
        pos=coords[selection]
        y=pos[:,0,None,None]+yoff;x=pos[:,1,None,None]+xoff
        shore=smooth(signed_spline,y,x)
        modulation=smooth(fields[0],y,x)
        shore+=smooth(shore_warp,y,x)
        inside=shore>0
        # The old native rectangle has exact boundary faces. So do the separate lake
        # and ocean assets. They own their surfaces on their respective sides.
        touched=distance_old[tuple(pos.T)]<2
        near_lake=ndimage.maximum_filter(np.isin(cls,[1,2]).astype('u1'),size=3)[tuple(pos.T)]!=0
        controlled=(touched|near_lake)[:,None,None]
        inside=np.where(controlled,node[tuple(pos.T)][:,None,None]|old_blocks[selection,None,None],inside)
        stage=triangles(native_water,y,x)
        bank_shape=shape_bank(shore,modulation,smooth(curvature,y,x))
        floor=stage-triangles(relative,y,x)*bank_shape
        water[selection]=np.where(inside,stage,np.nan)
        bed[selection]=np.where(inside,floor,np.nan)
    # Native control levels stay exact. The centre floor is shaped by local bank distance;
    # narrow edge cells are allowed shallower beds. The defined historical corridor is exact.
    channel_ids=ids[local]
    assert np.isfinite(water[channel_ids,SY//2,SX//2]).all()
    np.testing.assert_array_equal(water[channel_ids,SY//2,SX//2],levels)
    for p,q in zip(lakes-low,approaches-low):
        k=ids[tuple(q)]
        d=(p-q)
        assert np.abs(d).sum()==1
        normal=(d[0]*yoff[0]+d[1]*xoff[0])
        # Beyond the lake face water is level; on this half-cell the water grades
        # from lake-face level to the controlled first channel centre.
        centre=raw[tuple(q)]
        shore_z=centre+2*np.clip(normal,0,.5)*(head-centre)
        near=normal>0
        z=water[k].copy()
        water[k]=np.where(near,np.maximum(z,shore_z),z)
        bed[k]+=water[k]-z
    for k in np.flatnonzero(old_blocks):
        p=coords[k]+low
        i,j=p*[SY,SX]-origin-[SY//2,SX//2]
        water[k]=old_water[i:i+SY,j:j+SX];bed[k]=old_bed[i:i+SY,j:j+SX]
    fixed=np.broadcast_to(old_blocks[:,None,None],water.shape).copy()
    fixed[channel_ids,SY//2,SX//2]=True
    good=np.isfinite(water)
    graded=fill(water,fixed,sea_blocks,contacts)
    unresolved=good&~np.isfinite(graded)
    if unresolved.any():
        k,i,j=np.argwhere(unresolved)[0]
        raise ValueError(f'{unresolved.sum()} stranded water samples; first at {coords[k]+low} / {i},{j}; fixed {fixed[k,i,j]}')
    delta=graded[good]-water[good]
    assert delta.min()>=0. and delta.max()<.5, (delta.min(),delta.max())
    bed[good]+=delta;graded[~good]=np.nan
    np.testing.assert_array_equal(graded[fixed],water[fixed])
    assert np.all(graded[good]>bed[good])
    # Store only the physical wet blocks. Native registration and the exact coast are
    # sufficient to reassemble all heights without working-precision loss.
    use=good.any(axis=(1,2))
    retained=args.out/'CHANNEL.npz'
    np.savez_compressed(retained,coords=coords[use]+low,water_m=graded[use],bed_m=bed[use],
          old_block=old_blocks[use],sea_block=sea_blocks[use],native_subdivisions=[SY,SX],
          latitude_at_y0=lat0,longitude_at_x0=lon0,dlat_deg=dy,dlon_deg=dx)
    write(args.out/'BUILD.json',dict(status='PASS',registry=declared.record()['registry_sha256'],
          file=file_identity(retained),native_sources=len(yx),native_receivers=len(ocean),lake_faces=len(lakes),
          blocks=int(use.sum()),native_bounds=box,wet=int(good.sum()),fresh=int(good[~sea_blocks].sum()),
          previous_wet=int(good[old_blocks].sum()),additional_wet=int(good[~old_blocks].sum()),
          new_bank_pixels_in_adjoining_plain=int(good[(~node[tuple(coords.T)])&(~old_blocks)].sum()),
          wet_stage_lifts=int(np.sum(delta>0)),max_stage_lift_m=float(delta.max()),lake_stage_m=head,
          signed_native_depth_floor_m=float(min_depth),bed_range_m=[float(np.nanmin(bed)),float(np.nanmax(bed))],
          method=file_identity(Path(__file__)),flow_solver=file_identity(HERE/'hydrology.py'),
          source_releases=['24-74-absolute-water-001','northeastern-lake-complete-water-grade-controls-v1',
                           'northeastern-river-24-74-estuary-v1']))


if __name__=='__main__':
    dispatch(main)
