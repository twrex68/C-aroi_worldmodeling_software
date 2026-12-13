"""Context maps of the five checked plain-to-coast runs, using the registered native shoreline."""
import csv
import os
from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import ColorInterp
from rasterio.transform import from_bounds
from scipy import ndimage

from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.le34.edge_plan import gather
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent
EV = HERE.parent
RF = "v3_new_world/modeling/intermediates/rf1/"
TRANSFORM = RF + "c1/refit_drymatched_20260918/lp/candidate_transform.json"
TRANSFORM_SHA = "c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d"
KM_DEG = np.deg2rad(1.) * 10512.070
LAND = [215, 217, 185]
SEA = [94, 157, 180]
LAKE = [137, 187, 195]
JOIN = [207, 162, 93]
EXISTING = [146, 167, 123]
SHORE = [69, 118, 133]
W, H = 1610, 890


def registered(path, expected):
    actual = file_identity(path)
    assert actual['sha256'] == expected, path
    return actual


def extent(charts):
    b = np.asarray([c['bounds'] for c in charts])
    x0, y0 = b[:, :2].min(axis=0)
    x1, y1 = b[:, 2:].max(axis=0)
    cy = (y0 + y1) * .5
    cosine = np.cos(np.deg2rad(cy))
    dx = (x1 - x0) * 1.65
    dy = dx * cosine * H / W
    cx = (x0 + x1) / 2 + .065 * dx
    return tuple(map(float, (cx-dx/2, cy-dy/2, cx+dx/2, cy+dy/2)))


def raster_source(store, relative, role, identities):
    path = store / relative
    assert file_identity(path) == identities[relative], relative
    with rasterio.open(path) as ds:
        z = ds.read(1, masked=True).astype(float).filled(np.nan)
        wet = np.zeros(z.shape, bool)
        if ds.count >= 2:
            s = ds.read(2, masked=True).astype(float).filled(np.nan)
            wet = np.isfinite(s) & (s == 0) & ~np.isfinite(z)
        assert np.isfinite(z).any()
        return dict(source=relative, role=role, z=z, wet=wet, bounds=tuple(ds.bounds),
                    aff=ds.transform, crs=ds.crs)


def stamp(rgb, chart, x, y):
    aff = chart['aff']
    z = chart['z']
    col = np.floor((x-aff.c) / aff.a).astype(int)
    row = np.floor((y-aff.f) / aff.e).astype(int)
    inside_x = np.flatnonzero((col >= 0) & (col < z.shape[1]))
    inside_y = np.flatnonzero((row >= 0) & (row < z.shape[0]))
    if not len(inside_x) or not len(inside_y):
        return 0
    ri = row[inside_y]
    ci = col[inside_x]
    idx = np.ix_(ri, ci)
    dry = np.isfinite(z)
    if not dry.all():
        # Extend nearest dry material into NoData only for the slope derivative at the edge.
        near = ndimage.distance_transform_edt(~dry, return_distances=False, return_indices=True)
        zz = z[tuple(near)]
    else:
        zz = z
    lat = aff.f + (np.arange(len(z))+.5)*aff.e
    dlat = -aff.e * KM_DEG * 1000.
    dlon = aff.a * KM_DEG * 1000. * np.cos(np.deg2rad(lat))
    dy, dx = np.gradient(zz)
    gx = 3. * dx/dlon[:, None]
    gy = 3. * dy/dlat
    illumination = (.7071 + .5*(gx-gy))/np.sqrt(1+gx*gx+gy*gy)
    scale = np.clip(1. + 1.5*(illumination-.7071), .76, 1.14)
    color = JOIN if chart['role']=='join' else EXISTING
    shade = np.clip(np.asarray(color)*scale[idx][...,None], 0, 255)
    block = rgb[np.ix_(inside_y, inside_x)].copy()
    here = dry[idx]
    block[here] = shade[here]
    block[chart['wet'][idx]] = SEA
    rgb[np.ix_(inside_y, inside_x)] = block
    return int(here.sum())


def cartography(lon, lat, cls, lake, ocean_component, origin, degree_step, root):
    iy = (lat-origin[0])/degree_step[0]
    ix = (lon-origin[1])/degree_step[1]
    a = max(0, int(np.floor(iy.min()))-5)
    b = max(0, int(np.floor(ix.min()))-5)
    c = min(cls.shape[0], int(np.ceil(iy.max()))+6)
    d = min(cls.shape[1], int(np.ceil(ix.max()))+6)
    declared.require_inside('lp', [a,b,c,d], root=root)
    scene = ocean_component[a:c,b:d]
    assert scene.any() and (~scene).any()
    levels = ndimage.distance_transform_edt(~scene)-ndimage.distance_transform_edt(scene)
    ys, xs = np.broadcast_arrays(iy[:, None]-a, ix[None, :]-b)
    coords = np.stack((ys,xs))
    coast = ndimage.map_coordinates(levels,coords,order=1,prefilter=False,mode='nearest')
    # An interpolated native land/sea transition is regional cartography only.
    # One softened dark ink line keeps its location legible without offshore depth shading.
    water = np.clip(.5-coast/.055, 0., 1.)
    rgb = (1.-water[...,None])*np.array(LAND)+water[...,None]*np.array(SEA)
    inland = ((lake[a:c,b:d] > 0) | (cls[a:c,b:d] == 0)) & ~scene
    if inland.any():
        inside = ndimage.map_coordinates(inland.astype(float),coords,order=1,prefilter=False) >= .5
        rgb[inside]=LAKE
    stroke = .75*np.maximum(0.,1-np.abs(coast)/.075)
    rgb = rgb*(1-stroke[...,None]) + np.asarray(SHORE)*stroke[...,None]
    return np.asarray(np.round(rgb),'uint8'), [a,b,c,d], float(np.mean(coast<0))


def label_point(rgb, color, x, y):
    # Keep the text anchor well inside its mapped class and the visible frame.
    clear = np.all(rgb[::4,::4] == np.asarray(color), axis=2)
    clear[[0,-1],:] = False
    clear[:,[0,-1]] = False
    dist = ndimage.distance_transform_edt(clear)
    i,j = np.unravel_index(np.argmax(dist),dist.shape)
    assert dist[i,j] > 1
    return [float(x[4*j]), float(y[4*i])]


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0,0,7572,8192], root=root)
    store = Path(load_json(POLICY)['destination'])
    verified = load_json(EV/'ec35/verify_r5/out/VERIFIED.json')
    index = load_json(EV/'le34/survey_r1/out/CONTACTS.json')
    assert verified['status']=='PASS' and verified['registry']==index['registry']==declared.record()['registry_sha256']
    source_info = {s['id']:s['source'] for s in index['contacts']}
    _, _, contacts = gather(store)
    partition_spec = (RF+"partition_20260924_v17d_lp/lp_partition.npz",
                      "6c1a2c01bce5cd41e06374ed5f52843feb4af416e8b450ce0fa4fa474ad10ab1")
    partition = root/partition_spec[0]
    partition_id = registered(partition, partition_spec[1])
    registered(root/TRANSFORM, TRANSFORM_SHA)
    tr = NativeTransform.from_json(root/TRANSFORM)
    origin = np.array(tr.latlon(0.,0.))
    north = np.array(tr.latlon(1.,0.))-origin
    east = np.array(tr.latlon(0.,1.))-origin
    assert abs(north[1])+abs(east[0]) < 1.e-8
    with np.load(partition) as src:
        cls, lake = src['cls'], src['lake_id']
    labels, _ = ndimage.label(cls==0)
    assert labels[2336,7136] > 0
    marine = labels==labels[2336,7136]
    del labels
    snapshot = load_json(EV/'rg35/verify_r1/out/VERIFIED.json')
    build = load_json(store/snapshot['index'])
    inventory = store/build['products']
    manifest = load_json(store/snapshot['manifest'])
    assert file_identity(inventory)==manifest['files'][build['products']]
    with inventory.open(newline='',encoding='utf-8') as stream:
        identities={r['relative_file']:dict(bytes=int(r['bytes']),sha256=r['sha256']) for r in csv.DictReader(stream)}
    rows = []
    for key,item in verified['complete'].items():
        site = item['site']
        original = source_info[site]
        declared.require_inside('lp', original['native_bbox'], root=root)
        charts = [raster_source(store,c['terrain'],'join',identities) for c in item['charts']]
        frontage = raster_source(store, original['terrain'],'frontage',identities)
        assert np.all(frontage['wet'][:,-1]) and not np.any(frontage['wet'][:,:-1])
        assert all(abs(c['bounds'][2]-frontage['bounds'][0]) < 1.e-8 for c in charts)
        west = [raster_source(store,c['source'],'neighbour',identities) for c in contacts[key]['contacts']]
        bounds = extent([*charts,frontage])
        aff = from_bounds(*bounds,W,H)
        x = aff.c + (np.arange(W)+.5)*aff.a
        y = aff.f + (np.arange(H)+.5)*aff.e
        rgb, native_box, wet_fraction = cartography(x,y,cls,lake,marine,origin,[north[0],east[1]],root)
        assert .015 < wet_fraction < .97, (site,wet_fraction)
        for ch in [*west,frontage,*charts]:
            count = stamp(rgb,ch,x,y)
            if ch['role']!='neighbour':
                assert count > 0
        labels = dict(regional_land=label_point(rgb,LAND,x,y),ocean=label_point(rgb,SEA,x,y))
        name=site+'-coast-context.tif'
        dst=args.out/name
        with rasterio.open(dst,'w',driver='GTiff',dtype='uint8',count=3,width=W,height=H,
                           photometric='RGB',crs=frontage['crs'],transform=aff,compress='deflate',tiled=True) as ds:
            ds.write(rgb.transpose(2,0,1));ds.colorinterp=(ColorInterp.red,ColorInterp.green,ColorInterp.blue)
            ds.update_tags(role='Cartographic context of previously built 50 m coast-draining plain and frontage',
                           terrain_illumination_vertical_exaggeration=3,
                           native_partition_sha256=partition_id['sha256'],terrain_sources='|'.join(c['source'] for c in [*charts,frontage,*west]))
        with rasterio.open(dst) as ds:
            assert np.array_equal(ds.read().transpose(1,2,0),rgb) and ds.transform==aff and ds.crs==frontage['crs']
        shore_w = frontage['aff'].c+(frontage['z'].shape[1]-1)*frontage['aff'].a
        north_lat=frontage['bounds'][3];south_lat=frontage['bounds'][1]
        lat0=.5*(north_lat+south_lat);km_lon=KM_DEG*np.cos(np.deg2rad(lat0))
        wet_lon=shore_w+.5*frontage['aff'].a
        wet_iy=np.rint(((frontage['aff'].f+(np.arange(len(frontage['z']))+.5)*frontage['aff'].e)-origin[0])/north[0]).astype(int)
        wet_ix=int(np.rint((wet_lon-origin[1])/east[1]))
        assert np.all(marine[wet_iy,wet_ix])
        rows.append(dict(site=site,block=item['block'],file=name,identity=file_identity(dst),bounds=bounds,
                         native_box=native_box,sea_fraction=wet_fraction,reference_latitude=lat0,
                         join_length_km=max((c['bounds'][2]-c['bounds'][0])*km_lon for c in charts),
                         strip_height_km=(north_lat-south_lat)*KM_DEG,coastal_frontage_dry_length_km=(shore_w-frontage['bounds'][0])*km_lon,
                         marine_samples=int(frontage['wet'].sum()),west_draining_samples=item['route']['western_destinations'],
                         shoreline_contact_lonlat=[[float(shore_w),south_lat],[float(shore_w),north_lat]],
                         point_on_join=[.5*(min(c['bounds'][0] for c in charts)+frontage['bounds'][0]),lat0],
                         label_points=labels,
                         join_bounds=[min(c['bounds'][0] for c in charts),south_lat,frontage['bounds'][0],north_lat],
                         dry_samples=item['samples'],profile_height_range_m=[float(min(np.nanmin(c['z']) for c in charts)),float(max(np.nanmax(c['z']) for c in charts))],
                         constructed_sources=[dict(source=c['source'],role=c['role'],bounds=c['bounds']) for c in [*charts,frontage,*west]]))
    write(args.out/'CONTEXT.json',dict(status='PASS',rows=rows,registry=verified['registry'],
         native_partition=partition_id,coordinate_transform=TRANSFORM_SHA,cartographic_scale=3,
         colors=dict(regional_land=LAND,ocean=SEA,inland_water=LAKE,checked_join=JOIN,existing_terrain=EXISTING),
         scope='Registered regional geographic context. Shading occurs only inside extant measured terrain. Each checked 50 m sea column independently matches the connected native ocean.'))


if __name__=='__main__':
    dispatch(main)
