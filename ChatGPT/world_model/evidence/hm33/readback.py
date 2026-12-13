"""Reopen the published two-band GIS surface and independently follow the saved receivers."""
import os
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import Window

from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=root)
    store = Path(load_json(POLICY)['destination'])
    released = load_json(sorted(HERE.glob('export_r*/out/PUBLISHED.json'))[-1])
    receipt = released['release']
    path = store / receipt['manifest']
    assert file_identity(path)['sha256'] == receipt['sha256']
    manifest = load_json(path)
    for name, expected in manifest['files'].items():
        assert file_identity(store/name) == expected
    dirs = next(store/p for p in manifest['files'] if p.endswith('/receivers.npz'))
    restart = next(store/p for p in manifest['files'] if p.endswith('/terrain-and-drainage.npz'))
    with np.load(restart) as f:
        cells, z, sea, mask = (f[k] for k in ('coords','height_m','marine','ruled'))
        sy, sx = f['subdivision']
        angular_y, angular_x = float(f['dlat_deg']), float(f['dlon_deg'])
        lat0, lon0 = float(f['latitude_at_y0']), float(f['longitude_at_x0'])
    with np.load(dirs) as f:
        np.testing.assert_equal(f['coords'],cells)
        np.testing.assert_equal(f['marine'],sea)
        move, receiver = f['dy_dx'], f['receiver_code']
    assert np.isfinite(z).all() and (z[~sea] > 0).all() and (receiver[~sea] > 0).all()
    assert (z[sea]==0).all() and (receiver[sea]==0).all()
    with np.load(HERE/'survey_r1/out/35-65.npz') as f:
        by,bx = f['bbox'][:2]
        iy, ix = (cells - [by,bx]).T
        np.testing.assert_equal(f['patch'][iy,ix],mask)
        assert not (f['classes'][iy[~sea],ix[~sea]]==5).any()
        assert not f['previous'][iy[~sea],ix[~sea]].any()
        assert (f['marine'][iy[sea],ix[sea]]).all() and (f['stamp_id']==208).any()
    low = cells.min(axis=0)
    high = cells.max(axis=0)+1
    idmap = np.full(high-low+2, -1, np.int32)
    ry,rx = (cells-low+1).T
    idmap[ry,rx] = np.arange(len(cells))
    ry_local,rx_local = np.indices((sy,sx))
    destinations = np.empty(z.shape,np.int32)
    slopes = []
    reliefs = []
    nwater = nland = 0
    with rasterio.open(store/released['terrain']) as ds:
        assert ds.count==2 and ds.descriptions==('Land elevation','Marine water surface')
        assert np.isnan(ds.nodata) and ds.units==('m','m') and '10512070' in ds.crs.to_wkt()
        # Full-width strips include all unowned pixels, which must remain masked.
        for y in range(low[0],high[0],3):
            rows = min(3,high[0]-y)
            tile = ds.read(window=Window(0,(y-low[0])*sy,ds.width,rows*sy))
            valid = np.zeros(tile.shape,dtype=bool)
            for k in np.flatnonzero((cells[:,0]>=y)&(cells[:,0]<y+rows)):
                yy,xx = (cells[k]-[y,low[1]])*[sy,sx]
                band = int(sea[k]);sl = np.s_[yy:yy+sy,xx:xx+sx]
                actual = tile[band][sl]
                np.testing.assert_equal(actual,z[k])
                valid[band][sl] = True
                # A native control center lies midway across its own georeferenced fine window.
                lon,lat = ds.transform*((cells[k,1]-low[1]+.5)*sx,(cells[k,0]-low[0]+.5)*sy)
                np.testing.assert_allclose([lon,lat],[lon0+cells[k,1]*sx*angular_x,lat0-cells[k,0]*sy*angular_y],rtol=0,atol=1.e-10)
                pitch_y = 10512070*np.radians(angular_y)
                pitch_x = 10512070*np.cos(np.radians(lat))*np.radians(angular_x)
                assert 0<pitch_x<=50 and 0<pitch_y<=50
                dy,dx = move[receiver[k]].transpose(2,0,1)
                ly,lx = ry_local+dy,rx_local+dx
                dest = idmap[ry[k]+np.floor_divide(ly,sy),rx[k]+np.floor_divide(lx,sx)]
                assert (dest>=0).all()
                destinations[k] = (dest*sy+ly%sy)*sx+lx%sx
                if sea[k]:
                    nwater+=actual.size
                else:
                    assert (actual>z[dest,ly%sy,lx%sx]).all()
                    nland+=actual.size
                if mask[k]:
                    slope_y,slope_x = np.gradient(actual,pitch_y,pitch_x)
                    slopes.extend(np.degrees(np.arctan(np.hypot(slope_y[2:-2:5,2:-2:5],slope_x[2:-2:5,2:-2:5]))).ravel())
                    for ay in (0,sy-21):
                        for ax in (0,sx-21):
                            window = actual[ay:ay+21,ax:ax+21]
                            reliefs.append(float(np.ptp(window)))
            np.testing.assert_equal(np.isfinite(tile),valid)
    until=destinations.ravel()
    while True:
        following=until[until]
        if np.array_equal(following,until):
            break
        until=following
    terminals=(until//(sy*sx)).reshape(z.shape)
    assert sea[terminals].all() and np.unique(terminals[~sea]).size==3
    assert np.isin(np.unique(terminals[mask]),np.flatnonzero(sea)).all()
    assert (nland,nwater)==(released['points'],released['marine'])
    qs=[10,50,90,99]
    write(args.out/'READBACK.json',dict(status='PASS',registry_sha256=declared.record()['registry_sha256'],
          manifest=receipt['manifest'],manifest_sha256=receipt['sha256'],terrain=released['terrain'],
          dry_verified=nland,marine_stage_verified=nwater,ruled_points=released['ruled_points'],
          ruled_km2=released['ruled_km2'],all_dry_km2=released['domain_km2'],physical_blocks=released['by_block'],
          endings=[dict(yx=cells[k].tolist(),ruled_fine_cells=int((terminals[mask]==k).sum()),
                        all_dry_fine_cells=int((terminals[~sea]==k).sum())) for k in np.flatnonzero(sea)],
          signed_hill_morphology=dict(quantiles=qs,slope_samples=len(slopes),slope_degrees=np.percentile(slopes,qs).tolist(),
                   one_km_windows=len(reliefs),one_km_relief_m=np.percentile(reliefs,qs).tolist()),
          band1='Absolutely graded dry land',band2='Zero marine water surface only at the three joined native contacts'))


if __name__=='__main__':
    dispatch(main)
